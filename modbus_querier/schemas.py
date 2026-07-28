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


class PaginationMetadata(BaseModel):
    total_count: int
    page: int
    page_size: int


class PaginationResponse[T: BaseModel](BaseModel):
    metadata: PaginationMetadata
    data: list[T]
