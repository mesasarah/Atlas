import json
from fastapi import WebSocket


class ConnectionManager:
    """Tracks active WebSocket clients per run_id and broadcasts JSON events to them."""

    def __init__(self):
        self.active: dict[str, list[WebSocket]] = {}

    async def connect(self, run_id: str, ws: WebSocket):
        await ws.accept()
        self.active.setdefault(run_id, []).append(ws)

    def disconnect(self, run_id: str, ws: WebSocket):
        conns = self.active.get(run_id, [])
        if ws in conns:
            conns.remove(ws)
        if not conns and run_id in self.active:
            del self.active[run_id]

    async def broadcast(self, run_id: str, event: dict):
        dead = []
        for ws in self.active.get(run_id, []):
            try:
                await ws.send_text(json.dumps(event))
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.disconnect(run_id, ws)


manager = ConnectionManager()
