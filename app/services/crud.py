from typing import Any, Type
from sqlalchemy.orm import Session
from sqlalchemy import select

class CRUDService:
    def __init__(self, model: Type[Any]):
        self.model = model

    def list(self, db: Session, skip: int = 0, limit: int = 100):
        return db.execute(select(self.model).offset(skip).limit(limit)).scalars().all()

    def get(self, db: Session, obj_id: int):
        return db.get(self.model, obj_id)

    def create(self, db: Session, data: dict):
        obj = self.model(**data)
        db.add(obj)
        db.commit()
        db.refresh(obj)
        return obj

    def update(self, db: Session, obj_id: int, data: dict):
        obj = db.get(self.model, obj_id)
        if not obj:
            return None
        for k, v in data.items():
            setattr(obj, k, v)
        db.commit()
        db.refresh(obj)
        return obj

    def delete(self, db: Session, obj_id: int):
        obj = db.get(self.model, obj_id)
        if not obj:
            return False
        db.delete(obj)
        db.commit()
        return True
