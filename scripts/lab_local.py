"""Ingira o corpus sintético e execute as consultas documentadas no SQLite."""
import json
import re
import sqlite3
from contextlib import closing
from pathlib import Path


RAIZ = Path(__file__).resolve().parents[1]
CAMPOS = ("id", "unidade", "nota", "titulo", "conteudo")
FILTRO = re.compile(r"(unidade) eq '([^']+)'|(nota) le ([0-5])")
ORDEM = {"id asc": "a.id ASC", "nota asc,id asc": "a.nota ASC, a.id ASC"}


def ler_json(caminho):
    return json.loads((RAIZ / caminho).read_text(encoding="utf-8"))


def indexar(banco, avaliacoes):
    with banco:
        banco.execute("""
            CREATE TABLE avaliacoes (
                id TEXT PRIMARY KEY NOT NULL,
                unidade TEXT NOT NULL,
                nota INTEGER NOT NULL CHECK (nota BETWEEN 1 AND 5),
                titulo TEXT NOT NULL,
                conteudo TEXT NOT NULL
            )
        """)
        banco.execute("""
            CREATE VIRTUAL TABLE indice USING fts5(
                conteudo, content='avaliacoes', content_rowid='rowid',
                tokenize='unicode61 remove_diacritics 2'
            )
        """)
        banco.executemany(
            "INSERT INTO avaliacoes VALUES (?, ?, ?, ?, ?)",
            (tuple(avaliacao[campo] for campo in CAMPOS) for avaliacao in avaliacoes),
        )
        banco.execute("INSERT INTO indice(indice) VALUES ('rebuild')")


def consultar(banco, consulta):
    campos = [campo.strip() for campo in consulta["select"].split(",")]
    if not set(campos).issubset(CAMPOS):
        raise ValueError("A projeção contém campos desconhecidos.")
    selecao = ", ".join(f"a.{campo}" for campo in campos)
    sql = f"SELECT {selecao} FROM avaliacoes AS a"
    condicoes, parametros = [], []

    if consulta["search"] != "*":
        if consulta["searchFields"] != "conteudo":
            raise ValueError("O índice local pesquisa somente o campo conteudo.")
        sql += " JOIN indice ON indice.rowid = a.rowid"
        condicoes.append("indice MATCH ?")
        parametros.append(consulta["search"])

    if filtro := consulta.get("filter"):
        correspondencia = FILTRO.fullmatch(filtro)
        if not correspondencia:
            raise ValueError(f"Filtro local desconhecido: {filtro}")
        if unidade := correspondencia.group(2):
            condicoes.append("a.unidade = ?")
            parametros.append(unidade)
        else:
            condicoes.append("a.nota <= ?")
            parametros.append(int(correspondencia.group(4)))

    if condicoes:
        sql += " WHERE " + " AND ".join(condicoes)
    sql += " ORDER BY " + ORDEM[consulta["orderby"]]
    resultados = [dict(linha) for linha in banco.execute(sql, parametros)]
    return {"total": len(resultados), "documentos": resultados}


def main():
    avaliacoes = ler_json("dados/avaliacoes.json")
    consultas = ler_json("consultas/search-explorer.json")
    with closing(sqlite3.connect(":memory:")) as banco:
        banco.row_factory = sqlite3.Row
        indexar(banco, avaliacoes)
        resultados = {
            "ambiente": "SQLite FTS5",
            "documentos_ingeridos": len(avaliacoes),
            "consultas": [
                {"nome": item["nome"], **consultar(banco, item["consulta"])}
                for item in consultas
            ],
        }
    print(json.dumps(resultados, ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
