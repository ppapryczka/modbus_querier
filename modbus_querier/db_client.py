from typing import AsyncGenerator

from pymongo import AsyncMongoClient

from modbus_querier.config import CONFIG

# TODO - connection pool?
client = AsyncMongoClient(str(CONFIG.mongodb_host), port=CONFIG.mongodb_port)


async def get_mongo_client() -> AsyncGenerator[AsyncMongoClient, None]:
    async with AsyncMongoClient(
        str(CONFIG.mongodb_host), port=CONFIG.mongodb_port
    ) as client:
        yield client
