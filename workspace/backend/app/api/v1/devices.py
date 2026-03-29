from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.v1.auth import get_current_user, require_admin
from app.models.user import User
from app.models.device import DeviceManagement
from app.schemas.device import DeviceCreate, DeviceResponse, DeviceAddResponse
from app.services.device_service import add_device
from app.services.zabbix_client import get_zabbix_client
from sqlalchemy import func

router = APIRouter(prefix="/devices", tags=["设备管理"])


@router.post("/nanoguan", response_model=DeviceAddResponse)
def create_device(
    device_data: DeviceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    try:
        zabbix_hostid = add_device(device_data.ip, device_data.community)

        device_record = DeviceManagement(
            ip=device_data.ip,
            community=device_data.community,
            zabbix_hostid=zabbix_hostid,
            status="success",
            message="设备添加成功",
            created_by=current_user.id
        )
        db.add(device_record)
        db.commit()

        return DeviceAddResponse(
            success=True,
            message="设备已成功添加至 Zabbix",
            zabbix_hostid=zabbix_hostid
        )
    except Exception as e:
        device_record = DeviceManagement(
            ip=device_data.ip,
            community=device_data.community,
            status="failed",
            message=str(e),
            created_by=current_user.id
        )
        db.add(device_record)
        db.commit()

        return DeviceAddResponse(
            success=False,
            message=f"设备添加失败: {str(e)}",
            zabbix_hostid=None
        )


@router.get("", response_model=dict)
def get_devices(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    total = db.query(DeviceManagement).count()
    items = db.query(DeviceManagement).offset(skip).limit(limit).all()

    return {"total": total, "items": [DeviceResponse.model_validate(item) for item in items]}


@router.get("/stats", response_model=dict)
def get_device_stats():
    """获取设备统计信息（设备总数、在线设备、告警数）"""
    try:
        zabbix = get_zabbix_client()
        stats = zabbix.get_stats()
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取统计信息失败: {str(e)}")


@router.get("/hosts", response_model=dict)
def get_zabbix_hosts(
    status: str = None,
    current_user: User = Depends(get_current_user)
):
    """获取 Zabbix 主机列表

    Args:
        status: 过滤条件，online=仅返回在线主机，其他=返回全部
    """
    try:
        zabbix = get_zabbix_client()
        hosts = zabbix.get_hosts(status=status)
        return {"total": len(hosts), "items": hosts}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取主机列表失败: {str(e)}")


@router.get("/problems", response_model=dict)
def get_zabbix_problems(
    severity: int = None,
    current_user: User = Depends(get_current_user)
):
    """获取 Zabbix 实时问题（Problems）

    对应 Zabbix 的 "Problems by severity"
    """
    try:
        zabbix = get_zabbix_client()
        problems = zabbix.get_problems(severity=severity)
        return {"total": len(problems), "items": problems}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取实时告警失败: {str(e)}")
