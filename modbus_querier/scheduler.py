import asyncio

import pymodbus.client
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from modbus_querier.models import RegisterTypeEnum
from modbus_querier.scheduler_data import SchedulerData, get_scheduler_data

from pymodbus.client.mixin import ModbusClientMixin

async def scheduler_loop():
    scheduler = AsyncIOScheduler()
    scheduler.start()

    while True:
        # TODO - fix using updates from mongodb
        await create_schedule_jobs(scheduler)
        await asyncio.sleep(20)


async def create_schedule_jobs(scheduler: AsyncIOScheduler) -> None:
    scheduler_data: list[SchedulerData] = await get_scheduler_data()

    job_ids = [j.id for j in scheduler.get_jobs()]

    for data in scheduler_data:
        if str(data.register.id) not in job_ids:
            print(f"adding job for register: {data.register.id}")
            scheduler.add_job(
                read_modbus_register,
                trigger=CronTrigger.from_crontab(
                    f"*/{data.register.read_interval} * * * *"
                ),
                kwargs={"scheduler_data": data},
                id=str(data.register.id),
            )


async def read_modbus_register(scheduler_data: SchedulerData) -> None:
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
    print(value)
