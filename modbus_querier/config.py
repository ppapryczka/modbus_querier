from pydantic_settings import BaseSettings


class Config(BaseSettings):
    mongodb_host: str
    mongodb_port: int
    api_port: int = 5000


CONFIG = Config()
