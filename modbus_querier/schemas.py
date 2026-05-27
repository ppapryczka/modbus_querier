from pydantic import BaseModel

from modbus_querier.models import (
    ModbusData,
    ModbusDevice,
    ModbusRegister,
    ModbusRegisterBase,
)


class GetDevice(ModbusDevice):
    pass


class CreateDevice(BaseModel):
    name: str
    host: str
    port: int


class UpdateDevice(CreateDevice):
    pass


class GetRegister(ModbusRegister):
    pass


class CreateRegister(ModbusRegisterBase):
    pass


class UpdateRegister(CreateRegister):
    pass


class ModbusReadData(ModbusData):
    pass
