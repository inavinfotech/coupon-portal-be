from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class ApplicationBase(BaseModel):
    name: str
    is_active: Optional[bool] = True
    is_live_mode: Optional[bool] = False
    allowed_domains: Optional[str] = "*"

class ApplicationCreate(ApplicationBase):
    pass

class ApplicationUpdate(BaseModel):
    name: Optional[str] = None
    is_active: Optional[bool] = None
    is_live_mode: Optional[bool] = None
    allowed_domains: Optional[str] = None

class AppStatusUpdate(BaseModel):
    is_active: bool

class ApplicationResponse(ApplicationBase):
    id: str
    api_key: str
    api_secret: Optional[str] = None  # Populated only during creation for one-time reveal
    created_at: datetime

    class Config:
        from_attributes = True
