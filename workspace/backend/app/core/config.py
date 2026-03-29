from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Zabbix 配置
    ZABBIX_URL: str = "http://192.168.134.24:18080/api_jsonrpc.php"
    ZABBIX_USER: str = "Admin"
    ZABBIX_PASSWORD: str = "zabbix"

    # Grafana 配置
    GRAFANA_URL: str = "http://192.168.134.24:3000"
    GRAFANA_DASHBOARD_UID: str = "Bl2_wJ4mz"
    GRAFANA_API_KEY: str = ""  # 如需认证则填写

    # 数据库配置
    DB_HOST: str = "localhost"
    DB_PORT: int = 3306
    DB_USER: str = "root"
    DB_PASSWORD: str = "123456"
    DB_NAME: str = "smart_nms"

    # JWT 配置
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    @property
    def DATABASE_URL(self) -> str:
        return f"mysql+pymysql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    class Config:
        env_file = ".env"
        extra = "allow"


settings = Settings()
