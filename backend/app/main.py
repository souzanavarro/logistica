from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from .routes import router
from .routes_advanced import router_adv
from .routing import router_rt
from .upload_routes import router_upload
from .websocket import router_ws
from .metrics_endpoint import router_metrics
from .db import Base, engine
from .models_extra import Geofence, FuelLog, MaintenancePlan, Trip, ChecklistTemplate, ChecklistSubmission
from .metrics import requests_total, latency

Base.metadata.create_all(bind=engine)
app = FastAPI(title='Fleet Platform', version='1.0.0')
app.add_middleware(CORSMiddleware, allow_origins=['*'], allow_credentials=True, allow_methods=['*'], allow_headers=['*'])

@app.middleware('http')
async def metrics_middleware(request: Request, call_next):
    endpoint = request.url.path; requests_total.labels(endpoint=endpoint).inc()
    with latency.labels(endpoint=endpoint).time():
        response = await call_next(request)
    return response

app.include_router(router, prefix='/api')
app.include_router(router_adv, prefix='/api')
app.include_router(router_rt, prefix='/api')
app.include_router(router_upload, prefix='/api')
app.include_router(router_ws)
app.include_router(router_metrics)
