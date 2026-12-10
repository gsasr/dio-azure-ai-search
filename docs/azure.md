# Registro da prática no Azure AI Search

## Execução verificada em 10 de dezembro de 2026

- Serviço Azure AI Search na camada **Free**, região **Central US**.
- Índice `avaliacoes-cafeteria` criado pelo endpoint de índices da API REST.
- Carga direta pelo endpoint `POST /indexes/avaliacoes-cafeteria/docs/index` na API REST `2025-09-01`. O corpo teve um array `value` contendo as oito avaliações, cada uma com `"@search.action": "mergeOrUpload"`. Os oito status individuais indicaram sucesso.
- Consultas verificadas no **Search Explorer**, em exibição JSON. Para as consultas específicas, a projeção foi reduzida ao campo `id`.

| Consulta | `@odata.count` | IDs observados |
| --- | ---: | --- |
| Inventário | 8 | av-01 a av-08 |
| Café | 4 | av-01, av-02, av-06, av-07 |
| Café no Centro | 2 | av-01, av-02 |
| Notas baixas | 3 | av-08, av-02, av-06 |
| Frase “café frio” | 0 | Nenhum |
| Termos “café” e “frio” | 2 | av-02, av-06 |

## Roteiro para ingestão do Blob Storage

A carga direta foi a execução registrada. O indexador de Blob e a extensão de enriquecimento abaixo são procedimentos para uma execução futura.

### 1. Colocar a origem no Blob Storage

Use um serviço Azure AI Search e um contêiner privado no Blob Storage. Faça upload de [avaliacoes.json](../dados/avaliacoes.json) para uma pasta exclusiva do laboratório, por exemplo `dio-ai-search`. No Search, configure uma fonte de dados Blob chamada `avaliacoes-blob` apontando para o contêiner e o caminho virtual dessa pasta. Use um método de autenticação suportado pela conta de armazenamento e pelo serviço de pesquisa.

### 2. Configurar o índice e o indexador

1. Crie o índice `avaliacoes-cafeteria` em **Search management → Indexes** usando a definição em [indice.json](../azure/indice.json) ou os mesmos campos no formulário do portal. Se a interface da sua conta não oferecer edição JSON, envie o objeto à operação REST [Indexes — Create](https://learn.microsoft.com/en-us/rest/api/searchservice/indexes/create?view=rest-searchservice-2025-09-01).
2. Crie o indexador `avaliacoes-indexador` com [indexador.json](../azure/indexador.json). Se necessário, use a operação [Indexers — Create](https://learn.microsoft.com/en-us/rest/api/searchservice/indexers/create?view=rest-searchservice-2025-09-01). O modo `jsonArray` extrai um documento por objeto do arquivo. O mapeamento de `id` preserva a chave original de cada avaliação.
3. Abra o indexador em **Search management → Indexers**, execute **Run** se necessário e confira o histórico. Para esse corpus, o resultado esperado é oito itens processados e zero falhas.

| Campo | Tipo | Configuração |
| --- | --- | --- |
| `id` | `Edm.String` | Chave, filtrável, ordenável |
| `unidade` | `Edm.String` | Filtrável, facetável |
| `nota` | `Edm.Int32` | Filtrável, ordenável, facetável |
| `titulo` | `Edm.String` | Pesquisável |
| `conteudo` | `Edm.String` | Pesquisável |

Todos os campos podem ser retornados. O exemplo usa o analisador de texto padrão do Azure. O SQLite FTS5 usa outro tokenizador, então os resultados devem ser conferidos no próprio Search Explorer.

### 3. Consultar os documentos

1. Abra **Search Explorer** e selecione `avaliacoes-cafeteria`.
2. Na exibição JSON, copie o conteúdo de um objeto interno `consulta` de [search-explorer.json](../consultas/search-explorer.json).
3. Execute cada objeto individualmente. Compare `@odata.count` e os IDs de `value` com os [resultados locais](resultados-locais.json).
4. Para investigar uma divergência, volte à consulta de inventário. Confirme primeiro a contagem, os IDs e os campos e, em seguida, verifique a expressão do filtro ou a análise dos termos.

## Extensão de enriquecimento com IA

O enriquecimento é uma etapa adicional do indexador. Para extrair frases-chave, adicione ao índice um campo pesquisável e retornável `frasesChave` do tipo `Collection(Edm.String)`. Configure uma habilidade de extração de frases-chave com contexto `/document`, entrada de texto `/document/conteudo`, idioma padrão `pt` e saída `keyPhrases`. Adicione ao indexador o mapeamento da saída `/document/keyPhrases` para `frasesChave`, associe o conjunto de habilidades ao indexador e reprocesse os documentos. Confira as frases de cada avaliação em `select` e compare o resultado com o texto original. Essa extensão é um roteiro para execução posterior.

- [Microsoft Learn — Indexar blobs JSON](https://learn.microsoft.com/azure/search/search-how-to-index-azure-blob-json)
- [Microsoft Learn — Indexar vários documentos em um blob](https://learn.microsoft.com/azure/search/search-how-to-index-azure-blob-one-to-many)
- [Microsoft Learn — Habilidade de extração de frases-chave](https://learn.microsoft.com/azure/search/cognitive-search-skill-keyphrases)
