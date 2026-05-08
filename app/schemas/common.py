from datetime import datetime, date
from typing import Optional, Any
from pydantic import BaseModel, ConfigDict

class ORMBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)

class MessageOut(BaseModel):
    message: str

class IdOut(BaseModel):
    id: int
