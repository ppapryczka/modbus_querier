import datetime
from enum import Enum
from typing import Annotated, Literal

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field

PyObjectId = Annotated[str, BeforeValidator(str)]


class DataType(Enum):
    INT16 = "int16"
    UINT16 = "uint16"
    INT32 = "int32"
    UINT32 = "uint32"
    INT64 = "int64"
    UINT64 = "uint64"
    FLOAT32 = "float32"
    FLOAT64 = "float64"


class MongoDBModel(BaseModel):
    id: PyObjectId | None = Field(alias="_id", default=None)


def datetime_now() -> datetime.datetime:
    return datetime.datetime.now(datetime.timezone.utc)


class ModbusData(MongoDBModel):
    register_id: str

    value: int
    received_at: datetime.datetime = Field(default_factory=datetime_now)


class RegisterTypeEnum(str, Enum):
    COIL_REGISTER = "coil_register"
    DISCRETE = "discrete_input_register"
    HOLDING_REGISTER = "holding_register"
    INPUT_REGISTER = "input_register"


class ModbusRegisterBase(BaseModel):
    model_config = ConfigDict(use_enum_values=True)

    register_type: RegisterTypeEnum
    address: int
    data_type: DataType
    modbus_device_id: int
    read_interval: Literal[1, 2, 5, 10, 15, 20, 30, 60]


class ModbusRegister(MongoDBModel, ModbusRegisterBase):
    model_config = ConfigDict(frozen=True)

    device_id: str


class ModbusDevice(MongoDBModel):
    name: str
    host: str
    port: int
