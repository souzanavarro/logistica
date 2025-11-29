from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, JSON
from datetime import datetime
from .db import Base

class Geofence(Base):
    __tablename__ = 'geofences'
    id = Column(Integer, primary_key=True)
    tenant_id = Column(String(36), index=True)
    name = Column(String(120), nullable=False)
    type = Column(String(20), default='polygon')
    polygon = Column(JSON)
    speed_limit = Column(Float, default=90.0)
    idle_threshold_min = Column(Integer, default=10)

class Trip(Base):
    __tablename__ = 'trips'
    id = Column(Integer, primary_key=True)
    tenant_id = Column(String(36), index=True)
    vehicle_id = Column(Integer, ForeignKey('vehicles.id'))
    start_ts = Column(DateTime, default=datetime.utcnow)
    end_ts = Column(DateTime)
    start_lat = Column(Float)
    start_lon = Column(Float)
    end_lat = Column(Float)
    end_lon = Column(Float)
    distance_km = Column(Float, default=0.0)

class FuelLog(Base):
    __tablename__ = 'fuel_logs'
    id = Column(Integer, primary_key=True)
    tenant_id = Column(String(36), index=True)
    vehicle_id = Column(Integer, ForeignKey('vehicles.id'))
    ts = Column(DateTime, default=datetime.utcnow)
    liters = Column(Float)
    price_total = Column(Float)
    station = Column(String(120))

class MaintenancePlan(Base):
    __tablename__ = 'maintenance_plans'
    id = Column(Integer, primary_key=True)
    tenant_id = Column(String(36), index=True)
    vehicle_id = Column(Integer, ForeignKey('vehicles.id'))
    type = Column(String(50))
    due_km = Column(Float)
    due_date = Column(DateTime)
    due_engine_hours = Column(Float)
    status = Column(String(20), default='open')

class ChecklistTemplate(Base):
    __tablename__ = 'checklist_templates'
    id = Column(Integer, primary_key=True)
    tenant_id = Column(String(36), index=True)
    name = Column(String(100))
    items = Column(JSON)

class ChecklistSubmission(Base):
    __tablename__ = 'checklist_submissions'
    id = Column(Integer, primary_key=True)
    tenant_id = Column(String(36), index=True)
    vehicle_id = Column(Integer, ForeignKey('vehicles.id'))
    driver_id = Column(Integer, ForeignKey('drivers.id'))
    ts = Column(DateTime, default=datetime.utcnow)
    answers = Column(JSON)
    attachments = Column(JSON)
