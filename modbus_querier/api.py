import structlog
from bson import ObjectId
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.responses import Response

from modbus_querier.config import CONFIG
from modbus_querier.db import execute_pagination_query, get_mongo_client
from modbus_querier.schemas import (
    CreateDevice,
    CreateRegister,
    GetDevice,
    GetRegister,
    PaginationMetadata,
    PaginationResponse,
)

APP = FastAPI(title="Modbus Querier", version="1.0.0")


logger = structlog.get_logger()


@APP.get("/devices")
async def get_devices(
    db=Depends(get_mongo_client),
    page_size: int = CONFIG.page_size,
    page: int = 1,
) -> PaginationResponse[GetDevice]:
    logger.debug("getting devices")

    device_collection = db.modbus.get_collection("devices")
    results = await execute_pagination_query(device_collection, page, page_size)
    metadata = PaginationMetadata(
        total_count=results["metadata"][0]["totalCount"],
        page_size=page_size,
        page=page,
    )

    return PaginationResponse(
        metadata=metadata,
        data=[GetDevice.model_validate(r) for r in results["data"]],
    )


@APP.post("/devices")
async def create_device(
    device: CreateDevice, db=Depends(get_mongo_client)
) -> GetDevice:
    logger.debug("creating new device", device_data=device)

    device_collection = db.modbus.get_collection("devices")
    device_json = device.model_dump()
    device_json["registers"] = []
    result = await device_collection.insert_one(device_json)

    logger.info("new device created", device_id=str(result.inserted_id))

    return await device_collection.find_one({"_id": result.inserted_id})


@APP.delete("/devices/{device_id}")
async def delete_device(
    device_id: str,
    db=Depends(get_mongo_client),
) -> Response:
    logger.debug("deleting device", device_id=device_id)

    device_collection = db.modbus.get_collection("devices")
    delete_result = await device_collection.delete_one({"_id": ObjectId(device_id)})

    if delete_result.deleted_count == 1:
        logger.info("deleted device", device_id=device_id)
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    raise HTTPException(status_code=404, detail=f"Device {device_id} not found.")


@APP.get("/devices/{device_id}/registers")
async def get_registers(
    device_id: str,
    page_size: int = CONFIG.page_size,
    page: int = 1,
    db=Depends(get_mongo_client),
) -> PaginationResponse[GetRegister]:
    logger.debug("getting device registers", device_id=device_id)

    registers_collection = db.modbus.get_collection("registers")
    match_query = {"$match": {"device_id": device_id}}

    results = await execute_pagination_query(
        registers_collection, page, page_size, match_query
    )

    metadata = PaginationMetadata(
        total_count=results["metadata"][0]["totalCount"],
        page_size=page_size,
        page=page,
    )

    return PaginationResponse(
        metadata=metadata,
        data=[GetRegister.model_validate(r) for r in results["data"]],
    )


@APP.post("/devices/{device_id}/registers")
async def create_registers(
    device_id: str, register: CreateRegister, db=Depends(get_mongo_client)
) -> GetRegister:
    logger.debug("creating new register for device", device_id=device_id)

    devices_collection = db.modbus.get_collection("devices")
    device = await devices_collection.find({"_id": ObjectId(device_id)}).to_list(1000)

    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Device not found."
        )

    registers_collection = db.modbus.get_collection("registers")
    register_json = register.model_dump()
    register_json["device_id"] = device_id
    result = await registers_collection.insert_one(register_json)

    logger.info(
        "new register created",
        device_id=str(result.inserted_id),
        register_id=str(result.inserted_id),
    )

    return await registers_collection.find_one({"_id": result.inserted_id})


"""
@APP.get("/devices/{device_id}/registers/{register_id}/data")
async def get_register_data(
    device_id: str, register_id: int, db=Depends(get_mongo_client)
) -> list[]:
    devices_collection = db.modbus.get_collection("devices")
    device = await devices_collection.find({"_id": ObjectId(device_id)}).to_list(1000)

    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Device not found."
        )
"""

# TODO: create endpoints:
"""
- delete register
- update device
- update register
- get data for register
"""
