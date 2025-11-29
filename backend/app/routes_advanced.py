from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from .db import get_db
from .auth import create_access_token, USERS, get_current_tenant
from .models_extra import Geofence, FuelLog, MaintenancePlan, ChecklistTemplate, ChecklistSubmission
from .metrics import fuel_liters_total, fuel_cost_total

router_adv = APIRouter()

@router_adv.post('/token')
async def token(username: str, password: str):
    user = USERS.get(username)
    if not user or user['password'] != password:
        raise HTTPException(401, detail='invalid credentials')
    access = create_access_token({"sub": username, "tenant_id": user['tenant_id']})
    return {"access_token": access, "token_type": "bearer"}

@router_adv.post('/geofences')
async def create_geofence(g: dict, db: Session = Depends(get_db), tenant_id: str = Depends(get_current_tenant)):
    gf = Geofence(tenant_id=tenant_id, **g)
    db.add(gf); db.commit(); db.refresh(gf)
    return gf

@router_adv.get('/geofences')
async def list_geofences(db: Session = Depends(get_db), tenant_id: str = Depends(get_current_tenant)):
    return db.query(Geofence).filter_by(tenant_id=tenant_id).all()

@router_adv.post('/fuel')
async def add_fuel(f: dict, db: Session = Depends(get_db), tenant_id: str = Depends(get_current_tenant)):
    log = FuelLog(tenant_id=tenant_id, **f)
    db.add(log); db.commit(); db.refresh(log)
    # increment metrics
    vid = str(log.vehicle_id)
    fuel_liters_total.labels(vehicle_id=vid).inc(log.liters or 0)
    fuel_cost_total.labels(vehicle_id=vid).inc(log.price_total or 0)
    return log

@router_adv.get('/fuel/stats/{vehicle_id}')
async def fuel_stats(vehicle_id: int, db: Session = Depends(get_db), tenant_id: str = Depends(get_current_tenant)):
    from .models_extra import Trip, FuelLog
    trips = db.query(Trip).filter(Trip.vehicle_id==vehicle_id).all()
    total_km = sum(t.distance_km or 0 for t in trips)
    fuels = db.query(FuelLog).filter(FuelLog.vehicle_id==vehicle_id).all()
    liters = sum(f.liters or 0 for f in fuels)
    km_per_l = total_km / liters if liters>0 else None
    cost = sum(f.price_total or 0 for f in fuels)
    cost_per_km = cost/total_km if total_km>0 else None
    return {"total_km": total_km, "liters": liters, "km_per_l": km_per_l, "cost_total": cost, "cost_per_km": cost_per_km}

@router_adv.post('/maintenance/plan')
async def add_plan(p: dict, db: Session = Depends(get_db), tenant_id: str = Depends(get_current_tenant)):
    plan = MaintenancePlan(tenant_id=tenant_id, **p)
    db.add(plan); db.commit(); db.refresh(plan)
    return plan

@router_adv.get('/maintenance/due/{vehicle_id}')
async def due_maintenance(vehicle_id: int, db: Session = Depends(get_db), tenant_id: str = Depends(get_current_tenant)):
    from .models import Position
    now = datetime.utcnow()
    plans = db.query(MaintenancePlan).filter(MaintenancePlan.vehicle_id==vehicle_id, MaintenancePlan.status!='done').all()
    due = []
    for p in plans:
        reason = None
        if p.due_date and p.due_date <= now:
            reason = 'date'
        last = db.query(Position).filter(Position.vehicle_id==vehicle_id).order_by(Position.ts.desc()).first()
        if p.due_km and last and (last.odometer or 0) >= p.due_km:
            reason = (reason or '') + (' km' if reason else 'km')
        if reason:
            due.append({"plan_id": p.id, "type": p.type, "status": p.status, "reason": reason})
    return due

@router_adv.post('/checklist/template')
async def create_template(t: dict, db: Session = Depends(get_db), tenant_id: str = Depends(get_current_tenant)):
    tpl = ChecklistTemplate(tenant_id=tenant_id, **t)
    db.add(tpl); db.commit(); db.refresh(tpl)
    return tpl

@router_adv.post('/checklist/submit')
async def submit_checklist(s: dict, db: Session = Depends(get_db), tenant_id: str = Depends(get_current_tenant)):
    sub = ChecklistSubmission(tenant_id=tenant_id, **s)
    db.add(sub); db.commit(); db.refresh(sub)
    return sub
