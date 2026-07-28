import asyncio

import uvicorn
from uvicorn.config import Config as UvicornConfig

from modbus_querier.config import CONFIG
from modbus_querier.scheduler import scheduler_loop


async def main(server: uvicorn.Server) -> None:
    await asyncio.gather(server.serve(), scheduler_loop())


if __name__ == "__main__":
    config = UvicornConfig(
        app="modbus_querier.api:APP",
        host="0.0.0.0",
        port=CONFIG.api_port,
        reload=True,
        workers=4,
    )
    server = uvicorn.Server(config=config)

    asyncio.run(main(server))
