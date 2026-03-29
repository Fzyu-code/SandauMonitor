from app.services.zabbix_client import get_zabbix_client
from app.core.config import settings


def add_device(ip: str, community: str):
    template_name = "Huawei VRP by SNMP"
    group_name = "ENSP"

    zabbix_client = get_zabbix_client()
    zabbix_hostid = zabbix_client.create_host(ip, community, template_name, group_name)

    return zabbix_hostid
