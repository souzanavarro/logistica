import json, time
from datetime import datetime
try:
    import paho.mqtt.client as mqtt
except Exception:
    mqtt=None
from sqlalchemy.orm import Session
from .db import SessionLocal
from .models import Vehicle, Position
from .config import settings
from .websocket import broadcast

TOPIC='fleet/positions/#'

def on_message(client, userdata, msg):
    payload = json.loads(msg.payload.decode('utf-8'))
    device_id = payload.get('device_id')
    lat = float(payload['lat']); lon = float(payload['lon'])
    speed = float(payload.get('speed', 0)); heading = float(payload.get('heading', 0))
    ts = datetime.fromtimestamp(payload.get('ts', time.time()))
    db: Session = SessionLocal()
    try:
        vehicle = db.query(Vehicle).filter_by(device_id=device_id).first()
        if not vehicle: return
        pos = Position(vehicle_id=vehicle.id, ts=ts, lat=lat, lon=lon, speed=speed, heading=heading, payload=payload)
        db.add(pos); db.commit()
        try:
            import asyncio
            asyncio.run(broadcast(str(vehicle.id), json.dumps({'event':'position','vehicle_id':vehicle.id,'ts':ts.isoformat()})))
        except Exception:
            pass
    finally:
        db.close()

def run():
    if mqtt is None:
        raise RuntimeError('paho-mqtt not installed')
    client = mqtt.Client(); client.connect(settings.MQTT_HOST, settings.MQTT_PORT, 60)
    client.on_message = on_message; client.subscribe(TOPIC); client.loop_forever()

if __name__=='__main__': run()
