from datetime import datetime
from app.services.zabbix_client import get_zabbix_client
from app.core.database import SessionLocal
from app.models.alert import Alert
from sqlalchemy.dialects.mysql import insert
import logging

logger = logging.getLogger(__name__)


def pull_alerts():
    logger.info("开始拉取 Zabbix 告警...")
    db = SessionLocal()
    try:
        zabbix_client = get_zabbix_client()
        problems = zabbix_client.get_problems()

        for prob in problems:
            event_id = str(prob.get('eventid'))

            existing = db.query(Alert).filter(Alert.event_id == event_id).first()
            if existing:
                continue

            severity = int(prob.get('severity', 0))
            alert_time = datetime.fromtimestamp(int(prob.get('clock', 0)))

            # 信息级别(severity=1)默认已确认，告警及以上(severity>=2)默认未确认
            default_status = 1 if severity == 1 else 0

            new_alert = Alert(
                event_id=event_id,
                name=prob.get('name'),
                host=prob.get('hostname') or prob.get('host', {}).get('name', ''),
                severity=severity,
                time=alert_time,
                status=default_status
            )
            db.add(new_alert)

        db.commit()
        logger.info(f"本次同步 {len(problems)} 条告警")
    except Exception as e:
        logger.error(f"拉取告警失败: {e}")
        db.rollback()
    finally:
        db.close()
