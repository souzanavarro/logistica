from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from .db import get_db
from . import models, schemas
from .models_extra import Geofence
from .websocket import broadcast
from .rules import point_in_polygon
from .metrics import alerts_created, distance_km_total
import math, asyncio, json

router = APIRouter()

@router.get('/health')
async def health():
    return {'status':'ok'}

@router.post('/vehicles', response_model=schemas.VehicleOut)
def create_vehicle(v: schemas.VehicleCreate, db: Session = Depends(get_db)):
    vehicle = models.Vehicle(**v.model_dump())
    db.add(vehicle)
    db.commit()
    db.refresh(vehicle)
    return vehicle

@router.get('/vehicles', response_model=list[schemas.VehicleOut])
def list_vehicles(db: Session = Depends(get_db)):
    return db.query(models.Vehicle).all()


def haversine(lat1, lon1, lat2, lon2):
    R = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2-lat1)
    dlambda = math.radians(lon2-lon1)
    a = math.sin(dphi/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlambda/2)**2
    return 2*R*math.asin(math.sqrt(a))

@router.post('/positions', response_model=schemas.PositionOut)
def create_position(p: schemas.PositionIn, db: Session = Depends(get_db)):
    vehicle = db.query(models.Vehicle).get(p.vehicle_id)
    if not vehicle:
        raise HTTPException(404, detail='vehicle not found')
    position = models.Position(**p.model_dump())
    db.add(position)
    db.commit()
    db.refresh(position)

    tenant = vehicle.tenant_id
    geofences = db.query(Geofence).filter(Geofence.tenant_id==tenant).all()
    prev = db.query(models.Position).filter(models.Position.vehicle_id==vehicle.id, models.Position.id!=position.id).order_by(models.Position.ts.desc()).first()

    # Distance metric
    if prev:
        dkm = haversine(prev.lat, prev.lon, position.lat, position.lon)
        distance_km_total.labels(vehicle_id=str(vehicle.id)).inc(dkm)

    for gf in geofences:
        coords = gf.polygon.get('coords') if gf.polygon else []
        inside_now = point_in_polygon(position.lat, position.lon, coords) if coords else False
        inside_prev = point_in_polygon(prev.lat, prev.lon, coords) if (prev and coords) else False
        if inside_now and (position.speed or 0) > (gf.speed_limit or 90):
            alert = models.Alert(vehicle_id=vehicle.id, type='speed', severity='medium', message=f'Speed {position.speed:.1f} > {gf.speed_limit}', payload={'geofence_id': gf.id})
            db.add(alert); db.commit(); alerts_created.labels(type='speed').inc()
        if inside_now and prev:
            dt_min = (position.ts - prev.ts).total_seconds()/60.0
            if (position.speed or 0) < 1 and dt_min >= (gf.idle_threshold_min or 10):
                alert = models.Alert(vehicle_id=vehicle.id, type='idle', severity='low', message=f'Idle {dt_min:.1f}min >= {gf.idle_threshold_min}', payload={'geofence_id': gf.id})
                db.add(alert); db.commit(); alerts_created.labels(type='idle').inc()
        if inside_now and not inside_prev:
            db.add(models.Alert(vehicle_id=vehicle.id, type='geofence_enter', severity='info', message=f'Entered {gf.name}', payload={'geofence_id': gf.id})); db.commit(); alerts_created.labels(type='enter').inc()
        if (not inside_now) and inside_prev:
            db.add(models.Alert(vehicle_id=vehicle.id, type='geofence_exit', severity='info', message=f'Exited {gf.name}', payload={'geofence_id': gf.id})); db.commit(); alerts_created.labels(type='exit').inc()

    try:
        asyncio.run(broadcast(str(vehicle.id), json.dumps({'event':'position','vehicle_id':vehicle.id,'ts':position.ts.isoformat()})))
    except Exception:
        pass

    return position

@router.get('/positions/{vehicle_id}', response_model=list[schemas.PositionOut])
def list_positions(vehicle_id: int, db: Session = Depends(get_db)):
    return db.query(models.Position).filter(models.Position.vehicle_id == vehicle_id).order_by(models.Position.ts.desc()).limit(2000).all()
