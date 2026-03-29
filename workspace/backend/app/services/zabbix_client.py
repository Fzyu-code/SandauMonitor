from app.core.config import settings
import logging
import requests
import json

logger = logging.getLogger(__name__)


class ZabbixAPI:
    """直接使用 HTTP 请求的 Zabbix API 客户端"""
    
    def __init__(self, url):
        self.url = url
        self.auth_token = None
        self.headers = {'Content-Type': 'application/json-rpc'}
    
    def _do_request(self, method, params=None):
        """发送 API 请求"""
        request_data = {
            'jsonrpc': '2.0',
            'method': method,
            'params': params or {},
            'id': 1
        }
        
        # Zabbix 7.x 使用 HTTP 头中的认证
        headers = self.headers.copy()
        if self.auth_token:
            headers['Authorization'] = f'Bearer {self.auth_token}'
        
        logger.debug(f"发送请求: method={method}, params={params}, auth={self.auth_token}")
        
        response = requests.post(
            self.url,
            headers=headers,
            data=json.dumps(request_data)
        )
        logger.debug(f"响应状态: {response.status_code}")
        result = response.json()
        logger.debug(f"响应内容: {result}")
        
        if 'error' in result:
            logger.error(f"Zabbix API 错误: {result['error']}")
            raise Exception(result['error'])
        
        return result.get('result', [])
    
    def login(self, username, password):
        """登录 Zabbix"""
        # 调用 user.login 获取 token
        result = self._do_request(
            'user.login',
            {'username': username, 'password': password}
        )
        logger.info(f"user.login 返回: {result}")
        self.auth_token = result
        logger.info(f"设置 auth_token: {self.auth_token}")
        logger.info("Zabbix API 登录成功")
    
    def problem_get(self, **kwargs):
        """获取告警列表"""
        return self._do_request('problem.get', kwargs)
    
    def template_get(self, **kwargs):
        """获取模板"""
        return self._do_request('template.get', kwargs)
    
    def hostgroup_get(self, **kwargs):
        """获取主机组"""
        return self._do_request('hostgroup.get', kwargs)
    
    def host_create(self, **kwargs):
        """创建主机"""
        return self._do_request('host.create', kwargs)
    
    def event_acknowledge(self, eventids, message=""):
        """确认事件"""
        return self._do_request('event.acknowledge', {
            'eventids': eventids,
            'message': message
        })


class ZabbixClient:
    def __init__(self):
        self.zapi = None
        self._connect()

    def _connect(self):
        try:
            self.zapi = ZabbixAPI(settings.ZABBIX_URL)
            self.zapi.login(settings.ZABBIX_USER, settings.ZABBIX_PASSWORD)
            logger.info("Zabbix API 连接成功")
        except Exception as e:
            logger.error(f"Zabbix API 连接失败: {e}")
            raise

    def get_problems(self, severity: int = None):
        """获取 Zabbix 实时问题（Problems）

        Args:
            severity: 告警级别过滤 (0-5)
        """
        try:
            params = {
                'output': 'extend',
                'sortfield': 'eventid',
                'sortorder': 'DESC'
            }
            if severity is not None:
                params['severity'] = severity

            problems = self.zapi.problem_get(**params)

            result = []
            for p in problems:
                result.append({
                    'eventid': p.get('eventid'),
                    'name': p.get('name'),
                    'severity': int(p.get('severity', 0)),
                    'clock': p.get('clock'),
                    'acknowledged': p.get('acknowledged', '0'),
                    'status': p.get('status', '0'),
                    'opdata': p.get('opdata', '')
                })
            return result
        except Exception as e:
            logger.error(f"获取实时告警失败: {e}")
            return []

    def create_host(self, ip: str, community: str, template_name: str, group_name: str):
        try:
            templates = self.zapi.template_get(filter={"name": template_name})
            if not templates:
                raise Exception(f"模板 {template_name} 不存在")
            template_id = templates[0]['templateid']

            groups = self.zapi.hostgroup_get(filter={"name": group_name})
            if not groups:
                raise Exception(f"主机组 {group_name} 不存在")
            group_id = groups[0]['groupid']

            result = self.zapi.host_create(
                host=ip,
                interfaces=[{
                    "type": 2,
                    "main": 1,
                    "useip": 1,
                    "ip": ip,
                    "dns": "",
                    "port": "161",
                    "details": {
                        "version": 2,
                        "community": community
                    }
                }],
                groups=[{"groupid": group_id}],
                templates=[{"templateid": template_id}]
            )
            return result['hostids'][0]
        except Exception as e:
            logger.error(f"创建设备失败: {e}")
            raise

    def acknowledge_event(self, event_id: str, message: str = ""):
        try:
            self.zapi.event_acknowledge(event_id, message)
            return True
        except Exception as e:
            logger.error(f"确认告警失败: {e}")
            raise

    def get_stats(self):
        """获取设备统计信息"""
        try:
            # 获取主机总数（已启用的主机）
            hosts = self.zapi._do_request('host.get', {
                'countOutput': True,
                'filter': {'status': 0}
            })
            device_count = int(hosts) if hosts else 0

            # 获取在线主机数：接口实际可达（available=1）的主机
            all_hosts = self.zapi._do_request('host.get', {
                'output': ['hostid'],
                'filter': {'status': 0},
                'selectInterfaces': ['available']
            })
            online_count = sum(
                1 for h in all_hosts
                if any(i.get('available') == '1' for i in h.get('interfaces', []))
            )

            # 获取当前告警数 (Problem 状态)
            problems = self.zapi._do_request('problem.get', {
                'countOutput': True
            })
            alert_count = int(problems) if problems else 0

            return {
                'device_count': device_count,
                'online_count': online_count,
                'alert_count': alert_count
            }
        except Exception as e:
            logger.error(f"获取统计信息失败: {e}")
            return {
                'device_count': 0,
                'online_count': 0,
                'alert_count': 0
            }

    def get_hosts(self, status=None):
        """获取主机列表

        Args:
            status: 过滤条件，online=仅返回接口可达的主机，其他=返回全部已启用主机
        """
        try:
            params = {
                'output': ['hostid', 'name', 'status', 'lastaccess'],
                'filter': {'status': 0},  # 仅已启用主机
                'selectGroups': ['name'],
                'selectInterfaces': ['ip', 'available']
            }

            hosts = self.zapi._do_request('host.get', params)

            result = []
            for host in hosts:
                interfaces = host.get('interfaces', [])

                # 接口中任意一个 available=1 即视为在线
                is_online = any(i.get('available') == '1' for i in interfaces)

                if status == 'online' and not is_online:
                    continue

                ip = interfaces[0].get('ip', '') if interfaces else ''

                groups = []
                if host.get('groups'):
                    groups = [g.get('name', '') for g in host['groups']]

                result.append({
                    'id': host.get('hostid'),
                    'ip': ip,
                    'name': host.get('name'),
                    'status': '在线' if is_online else '离线',
                    'group': ', '.join(groups) if groups else '-',
                    'last_check': host.get('lastaccess')
                })

            return result
        except Exception as e:
            logger.error(f"获取主机列表失败: {e}")
            return []


_zabbix_client = None


def get_zabbix_client() -> ZabbixClient:
    global _zabbix_client
    if _zabbix_client is None:
        _zabbix_client = ZabbixClient()
    return _zabbix_client
