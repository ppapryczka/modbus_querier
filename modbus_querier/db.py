from typing import AsyncGenerator

from fastapi import HTTPException
from pymongo import AsyncMongoClient
from pymongo.asynchronous.collection import AsyncCollection

from modbus_querier.config import CONFIG

# TODO - connection pool?
client = AsyncMongoClient(str(CONFIG.mongodb_host), port=CONFIG.mongodb_port)


async def get_mongo_client() -> AsyncGenerator[AsyncMongoClient, None]:
    async with AsyncMongoClient(
        str(CONFIG.mongodb_host), port=CONFIG.mongodb_port
    ) as client:
        yield client


async def execute_pagination_query(
    collection: AsyncCollection,
    page: int,
    page_size: int,
    match_query: dict | None = None,
) -> dict:
    query = [
        {
            "$facet": {
                "metadata": [{"$count": "totalCount"}],
                "data": [{"$skip": (page - 1) * page_size}, {"$limit": page_size}],
            }
        }
    ]

    if match_query:
        # match have to be first
        query = [match_query] + query

    cursor = await collection.aggregate(query)

    results = await cursor.to_list()
    if len(results) != 1:
        raise HTTPException(status_code=500, detail="Error while executing query.")

    return results[0]
