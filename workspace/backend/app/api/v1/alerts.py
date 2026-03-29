from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.v1.auth import get_current_user
from app.models.user import User
from app.models.alert import Alert
from app.schemas.alert import AlertResponse, AlertWithSolutions
from app.services.alert_service import match_solutions

router = APIRouter(prefix="/alerts", tags=["告警"])


@router.get("", response_model=dict)
def get_alerts(
    page: int = 1,
    size: int = 10,
    severity: int = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Alert)

    if severity is not None:
        query = query.filter(Alert.severity == severity)

    total = query.count()
    items = query.order_by(Alert.time.desc()).offset((page - 1) * size).limit(size).all()

    return {"total": total, "items": [AlertResponse.model_validate(item) for item in items]}


@router.get("/{alert_id}/solutions", response_model=AlertWithSolutions)
def get_alert_solutions(
    alert_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="告警不存在"
        )

    matched_solutions = match_solutions(alert.name, db)

    return AlertWithSolutions(
        alert=alert,
        solutions=[{
            "id": s.id,
            "title": s.title,
            "keywords": s.keywords,
            "solution": s.solution
        } for s in matched_solutions]
    )


@router.post("/{alert_id}/ack", status_code=status.HTTP_200_OK)
def acknowledge_alert(
    alert_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="告警不存在"
        )

    alert.status = 1
    db.commit()

    return {"message": "告警已确认"}


@router.post("/{alert_id}/unack", status_code=status.HTTP_200_OK)
def unacknowledge_alert(
    alert_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="告警不存在"
        )

    alert.status = 0
    db.commit()

    return {"message": "已取消确认"}
