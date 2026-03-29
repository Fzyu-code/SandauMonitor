from typing import List
from sqlalchemy.orm import Session
from app.models.knowledge import KnowledgeBase


def match_solutions(alert_name: str, db: Session) -> List[KnowledgeBase]:
    if not alert_name:
        return []

    kb_entries = db.query(KnowledgeBase).filter(KnowledgeBase.deleted_at.is_(None)).all()
    matched = []

    for entry in kb_entries:
        if not entry.keywords:
            continue

        keywords = [k.strip() for k in entry.keywords.split(',')]
        for kw in keywords:
            if kw and (kw.lower() in alert_name.lower() or alert_name.lower() in kw.lower()):
                matched.append(entry)
                break

    return matched
