import asyncio

import pymodbus.client
import structlog
from apscheduler.job import Job
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from pymodbus.client import ModbusTcpClient
from pymodbus.client.mixin import ModbusClientMixin
from pymongo import AsyncMongoClient

from modbus_querier.config import CONFIG
from modbus_querier.models import RegisterTypeEnum, ModbusRegister
from modbus_querier.scheduler_data import SchedulerData, get_scheduler_data

logger = structlog.get_logger()

class Scheduler:
    def __init__(self) -> None:
        self._scheduler = AsyncIOScheduler()
        self._job_hashes = {}
        self._scheduler.start()

    def _add_job(self, scheduler_data: SchedulerData, data_hash: int | None = None) -> None:
        logger.info("adding new job", register_id = scheduler_data.register.id)

        if data_hash is None:
            data_hash = hash(scheduler_data.register)

        self._scheduler.add_job(
            self._read_modbus_register,
            trigger=CronTrigger.from_crontab(
                f"*/{scheduler_data.register.read_interval} * * * *"
            ),
            kwargs={"scheduler_data": scheduler_data},
            id=str(scheduler_data.register.id),
        )
        self._job_hashes[scheduler_data.register.id] = data_hash

    def _remove_job(self, job_id: str) -> None:
        logger.info("removing job", register_id = job_id)

        self._scheduler.remove_job(job_id)
        del self._job_hashes[job_id]


    async def create_scheduler_jobs(self):
        scheduler_data: list[SchedulerData] = await get_scheduler_data()

        job_ids = {j.id for j in self._scheduler.get_jobs()}
        register_ids = {s.register.id for s in scheduler_data}

        for data in scheduler_data:
            register_id = str(data.register.id)
            if register_id not in job_ids:
                self._add_job(data)
            else:
                current_hash = self._job_hashes[register_id]
                if current_hash != hash(data.register):
                    self._remove_job(register_id)
                    self._add_job(data)

        job_ids = {j.id for j in self._scheduler.get_jobs()}

        not_existing_registers = register_ids - job_ids
        for to_remove in not_existing_registers:
            self._scheduler.remove_job(to_remove)


    @staticmethod
    async def _read_modbus_register(scheduler_data: SchedulerData) -> None:
        client = pymodbus.client.AsyncModbusTcpClient(
            host=scheduler_data.device.host, port=scheduler_data.device.port
        )
        await client.connect()

        read_func = {
            RegisterTypeEnum.COIL_REGISTER: client.read_coils,
            RegisterTypeEnum.DISCRETE: client.read_discrete_inputs,
            RegisterTypeEnum.HOLDING_REGISTER: client.read_holding_registers,
            RegisterTypeEnum.INPUT_REGISTER: client.read_input_registers,
        }[scheduler_data.register.register_type]

        data_type = ModbusClientMixin.DATATYPE[scheduler_data.register.data_type.upper()]
        count = data_type.value[1]

        result = await read_func(
            address=scheduler_data.register.address,
            count=count,
            device_id=scheduler_data.register.modbus_device_id,
        )


        value = client.convert_from_registers(result.registers, data_type)

        modbus_data = {
            "register_id": scheduler_data.register.id,
            "value": value,
        }

        async with AsyncMongoClient(
                str(CONFIG.mongodb_host), port=CONFIG.mongodb_port
        ) as client:
            data_collection = client.modbus.get_collection("data")
            result = await data_collection.insert_one(modbus_data)
            logger.info("data read", register_id = str(scheduler_data.register.id), value = value)


async def scheduler_loop():
    scheduler = Scheduler()

    while True:
        # TODO - fix using updates from mongodb
        await scheduler.create_scheduler_jobs()
        await asyncio.sleep(20)

