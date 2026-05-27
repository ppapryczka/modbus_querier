import dataclasses

from pymongo import AsyncMongoClient

from modbus_querier.config import CONFIG
from modbus_querier.models import ModbusDevice, ModbusRegister


@dataclasses.dataclass
class SchedulerData:
    device: ModbusDevice
    register: ModbusRegister


async def get_scheduler_data() -> list[SchedulerData]:
    async with AsyncMongoClient(
        str(CONFIG.mongodb_host), port=CONFIG.mongodb_port
    ) as client:
        devices_collection = client.modbus.get_collection("devices")
        devices: list[ModbusDevice] = [
            ModbusDevice(**d) for d in await devices_collection.find().to_list(1000)
        ]
        id_device_map = {d.id: d for d in devices}

        registers_collection = client.modbus.get_collection("registers")
        registers: list[ModbusRegister] = [
            ModbusRegister(**p) for p in await registers_collection.find().to_list(1000)
        ]

    return [
        SchedulerData(register=r, device=id_device_map[r.device_id]) for r in registers
    ]
