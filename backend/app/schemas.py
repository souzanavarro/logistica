from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime

class VehicleCreate(BaseModel):
    plate: str
    model: Optional[str] = None
    year: Optional[int] = None
    device_id: Optional[str] = None
    capacity_kg: Optional[float] = None
    tenant_id: Optional[str] = None

class VehicleOut(VehicleCreate):
    id: int
    class Config:
        from_attributes = True

class PositionIn(BaseModel):
    vehicle_id: int
    ts: Optional[datetime] = None
    lat: float
    lon: float
    speed: Optional[float] = 0.0
    heading: Optional[float] = 0.0
    odometer: Optional[float] = 0.0
    payload: Optional[Any] = None

class PositionOut(PositionIn):
    id: int
    class Config:
        from_attributes = True
