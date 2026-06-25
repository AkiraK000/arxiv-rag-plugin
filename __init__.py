import json
from .rag import search_papers
from .indexer import index_vault

def register(ctx):
    schema = {
        "name": "search_research",
        "description": (
            "Search indexed scientific papers in the local knowledge base. "
            "Use when asked about research topics, papers, findings, or methodologies. "
            "Returns relevant chunks from papers with source attribution."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Natural language search query"
                },
                "n_results": {
                    "type": "integer",
                    "default": 5,
                    "description": "Number of chunks to return"
                },
                "cluster": {
                    "type": "string",
                    "description": "Optional: filter by topic cluster slug e.g. retrieval-augmented-generation"
                }
            },
            "required": ["query"]
        }
    }

    def handle(params, **kwargs):
        try:
            results = search_papers(
                query=params["query"],
                n_results=params.get("n_results", 5),
                cluster=params.get("cluster")
            )
            return json.dumps(results, ensure_ascii=False, indent=2)
        except Exception as e:
            return json.dumps({"error": str(e)})

    ctx.register_tool(
        name="search_research",
        toolset="research_rag",
        schema=schema,
        handler=handle,
        description="Semantic search over indexed scientific papers",
    )