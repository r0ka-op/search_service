import os

from dotenv import load_dotenv
from elasticsearch import AsyncElasticsearch

load_dotenv()

ES_URL = os.getenv("ES_URL", "http://localhost:9200")
INDEX_NAME = "documents"

es_client = AsyncElasticsearch(ES_URL)


async def create_index_if_not_exists():
    exists = await es_client.indices.exists(index=INDEX_NAME)
    if not exists:
        await es_client.indices.create(
            index=INDEX_NAME,
            mappings={
                "properties": {
                    "id": {"type": "keyword"},
                    "text": {"type": "text"},
                }
            },
        )


async def index_document(doc_id: int, text: str):
    await es_client.index(index=INDEX_NAME, id=str(doc_id), document={"id": doc_id, "text": text})


async def delete_document_from_index(doc_id: int):
    try:
        await es_client.delete(index=INDEX_NAME, id=str(doc_id))
    except Exception:
        # если документа в индексе нет - не страшно, просто игнорируем
        pass


async def search_ids_by_text(query: str, size: int = 20):
    result = await es_client.search(
        index=INDEX_NAME,
        query={"match": {"text": query}},
        size=size,
    )
    hits = result["hits"]["hits"]
    return [int(hit["_id"]) for hit in hits]
