# Azure AI Search — ingestão, indexação e busca de documentos

Laboratório da DIO sobre mineração de conhecimento. O cenário usa oito avaliações fictícias de cafeterias em três unidades para investigar temas como temperatura do café, tempo de espera e atendimento.

## Visão geral

| Etapa | Implementação | Verificação |
| --- | --- | --- |
| Ingestão | Um arquivo JSON com um objeto por avaliação | 8 avaliações com chaves únicas |
| Indexação | Índice de texto para o conteúdo e campos estruturados para unidade e nota | A consulta de inventário recuperou os oito IDs |
| Exploração | Busca por termos, frase exata, filtro e ordenação | Seis consultas com resultados registrados |

As verificações foram executadas localmente com SQLite FTS5 e em um serviço Azure AI Search Free. No Azure, os oito documentos foram enviados diretamente pela API, e as seis consultas produziram as mesmas contagens e correspondências no Search Explorer. O [registro do Azure](docs/azure.md) detalha a execução e inclui o roteiro para Blob Storage e enriquecimento com IA.

## Reproduzir a prática local

Com Python 3.8 ou superior e uma distribuição de SQLite com FTS5, execute na raiz do repositório:

```bash
python3 scripts/lab_local.py
```

O script lê o [corpus sintético](dados/avaliacoes.json), carrega os dados em memória, constrói o índice FTS5 e executa as [consultas](consultas/search-explorer.json). A saída completa está em [resultados-locais.json](docs/resultados-locais.json). O arquivo de consultas contém exemplos para o Search Explorer. O script local traduz o subconjunto usado pelo laboratório para SQL e FTS5.

## Resultados e insights

| Consulta | Total no SQLite e no Azure | IDs retornados |
| --- | ---: | --- |
| Inventário | 8 | av-01 a av-08 |
| Termo `café` no conteúdo | 4 | av-01, av-02, av-06, av-07 |
| Termo `café` na unidade Centro | 2 | av-01, av-02 |
| Nota menor ou igual a 2 | 3 | av-08, av-02, av-06 |
| Frase exata `"café frio"` | 0 | Nenhum |
| Termos `café` e `frio` no mesmo conteúdo | 2 | av-02, av-06 |

- A busca por frase perdeu dois relatos de café frio. Nos textos, as expressões eram “café chegou frio” e “café estava frio”. Exigir os dois termos recuperou os documentos em ambos os casos.
- A busca por `café` deixou de fora a avaliação do cappuccino. A escolha de palavras do cliente interfere na cobertura. Um mapa de sinônimos ou busca semântica seria uma hipótese para um experimento posterior.
- O filtro por nota revelou um pedido incompleto na Vila Nova que a consulta sobre café frio não alcançou. Metadados numéricos e texto livre respondem a perguntas diferentes.
- A amostra tem oito documentos sintéticos. As contagens demonstram o comportamento das consultas e servem como referência para reproduzir o teste.

## Arquivos

| Caminho | Conteúdo |
| --- | --- |
| [dados/avaliacoes.json](dados/avaliacoes.json) | Corpus sintético |
| [azure/indice.json](azure/indice.json) | Esquema do índice no Azure AI Search |
| [azure/indexador.json](azure/indexador.json) | Indexador Blob com análise de array JSON |
| [consultas/search-explorer.json](consultas/search-explorer.json) | Consultas para copiar ao Search Explorer |
| [scripts/lab_local.py](scripts/lab_local.py) | Ingestão, indexação e execução local |
| [docs/resultados-locais.json](docs/resultados-locais.json) | Evidência da execução local |
| [docs/azure.md](docs/azure.md) | Evidência no Azure, roteiro de ingestão por Blob e extensão com IA |

## Referências

- [Roteiro indicado pela DIO — Explore an Azure AI Search index (UI)](https://microsoftlearning.github.io/mslearn-ai-fundamentals/Instructions/Labs/11-ai-search.html)
- [Microsoft Learn — Criar uma solução de mineração de conhecimento](https://learn.microsoft.com/pt-br/training/modules/ai-knowldge-mining/)
- [Microsoft Learn — Search Explorer](https://learn.microsoft.com/pt-br/azure/search/search-explorer)
