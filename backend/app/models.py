from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from .db import Base

class Vehicle(Base):
    __tablename__ = 'vehicles'
    id = Column(Integer, primary_key=True, index=True)
    plate = Column(String(20), unique=True, nullable=False)
    model = Column(String(100))
    year = Column(Integer)
    device_id = Column(String(100), unique=True)
    capacity_kg = Column(Float)
    tenant_id = Column(String(36), index=True)

    positions = relationship("Position", back_populates="vehicle")

class Driver(Base):
    __tablename__ = 'drivers'
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    license_category = Column(String(10))
    tenant_id = Column(String(36), index=True)

class Position(Base):
    __tablename__ = 'positions'
    id = Column(Integer, primary_key=True, index=True)
    vehicle_id = Column(Integer, ForeignKey('vehicles.id'), index=True)
    ts = Column(DateTime, default=datetime.utcnow, index=True)
    lat = Column(Float, nullable=False)
    lon = Column(Float, nullable=False)
    speed = Column(Float, default=0.0)
    heading = Column(Float, default=0.0)
    odometer = Column(Float, default=0.0)
    payload = Column(JSON)

    vehicle = relationship("Vehicle", back_populates="positions")

class Alert(Base):
    __tablename__ = 'alerts'
    id = Column(Integer, primary_key=True, index=True)
    vehicle_id = Column(Integer, ForeignKey('vehicles.id'))
    ts = Column(DateTime, default=datetime.utcnow)
    type = Column(String(50), index=True)
    severity = Column(String(20))
    message = Column(String(255))
    payload = Column(JSON)
