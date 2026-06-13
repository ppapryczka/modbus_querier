import structlog
from bson import ObjectId
from fastapi import Depends, FastAPI, HTTPException
from starlette import status

from modbus_querier.db_client import get_mongo_client
from modbus_querier.schemas import CreateDevice, CreateRegister, GetDevice, GetRegister

APP = FastAPI(title="Modbus Querier", version="1.0.0")


logger = structlog.get_logger()

@APP.post(
    "/devices",
    response_description="Add new device",
    response_model=GetDevice,
    status_code=status.HTTP_201_CREATED,
    response_model_by_alias=False,
)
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


@APP.get("/devices")
async def get_devices(db=Depends(get_mongo_client)) -> list[GetDevice]:
    device_collection = db.modbus.get_collection("devices")
    result = await device_collection.find().to_list(1000)
    return result


@APP.get("/devices/{device_id}/registers")
async def get_device_registers(
    device_id: str, db=Depends(get_mongo_client)
) -> list[GetRegister]:
    # TODO - make pagination
    registers_collection = db.modbus.get_collection("registers")
    registers = await registers_collection.find({"device_id": device_id}).to_list(1000)
    return registers


@APP.post("/devices/{device_id}/registers")
async def create_registers(
    device_id: str, register: CreateRegister, db=Depends(get_mongo_client)
) -> GetRegister:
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
    return await registers_collection.find_one({"_id": result.inserted_id})

# TODO: create endpoints:
"""
- delete device
- delete register
- update device
- update register
- get data for register
"""