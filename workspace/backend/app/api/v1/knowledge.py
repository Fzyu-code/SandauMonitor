from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.core.database import get_db
from app.api.v1.auth import get_current_user, require_admin
from app.models.user import User
from app.models.knowledge import KnowledgeBase
from app.schemas.knowledge import KnowledgeBaseCreate, KnowledgeBaseUpdate, KnowledgeBaseResponse

router = APIRouter(prefix="/kb", tags=["知识库"])


@router.get("", response_model=dict)
def get_knowledge_list(
    page: int = 1,
    size: int = 10,
    keyword: str = "",
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(KnowledgeBase).filter(KnowledgeBase.deleted_at.is_(None))

    if keyword:
        query = query.filter(
            (KnowledgeBase.title.contains(keyword)) |
            (KnowledgeBase.keywords.contains(keyword))
        )

    total = query.count()
    items = query.offset((page - 1) * size).limit(size).all()

    return {"total": total, "items": [KnowledgeBaseResponse.model_validate(item) for item in items]}


@router.post("", response_model=KnowledgeBaseResponse, status_code=status.HTTP_201_CREATED)
def create_knowledge(
    kb_data: KnowledgeBaseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    new_kb = KnowledgeBase(
        title=kb_data.title,
        keywords=kb_data.keywords,
        solution=kb_data.solution,
        created_by=current_user.id
    )
    db.add(new_kb)
    db.commit()
    db.refresh(new_kb)
    return new_kb


@router.put("/{kb_id}", response_model=KnowledgeBaseResponse)
def update_knowledge(
    kb_id: int,
    kb_data: KnowledgeBaseUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    kb = db.query(KnowledgeBase).filter(KnowledgeBase.id == kb_id, KnowledgeBase.deleted_at.is_(None)).first()
    if not kb:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="知识库条目不存在"
        )

    if kb_data.title is not None:
        kb.title = kb_data.title
    if kb_data.keywords is not None:
        kb.keywords = kb_data.keywords
    if kb_data.solution is not None:
        kb.solution = kb_data.solution

    db.commit()
    db.refresh(kb)
    return kb


@router.delete("/{kb_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_knowledge(
    kb_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    kb = db.query(KnowledgeBase).filter(KnowledgeBase.id == kb_id, KnowledgeBase.deleted_at.is_(None)).first()
    if not kb:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="知识库条目不存在"
        )

    kb.deleted_at = func.now()
    db.commit()
    return None
