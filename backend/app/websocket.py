from fastapi import APIRouter, WebSocket
from typing import Dict, Set

router_ws = APIRouter()
subscribers: Dict[str, Set[WebSocket]] = {}

@router_ws.websocket('/ws/vehicles/{vehicle_id}')
async def ws_vehicle(websocket: WebSocket, vehicle_id: str):
    await websocket.accept()
    subs = subscribers.setdefault(vehicle_id, set())
    subs.add(websocket)
    try:
        while True:
            await websocket.receive_text()
    except Exception:
        subs.remove(websocket)

async def broadcast(vehicle_id: str, message: str):
    for ws in subscribers.get(vehicle_id, set()).copy():
        try:
            await ws.send_text(message)
        except Exception:
            subscribers[vehicle_id].discard(ws)
