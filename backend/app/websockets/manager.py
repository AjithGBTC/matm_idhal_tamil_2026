import asyncio
from collections import defaultdict
from fastapi import WebSocket


class ConnectionManager:
    def __init__(self) -> None:
        self._connections: dict[int, set[WebSocket]] = defaultdict(set)
        self._lock = asyncio.Lock()

    async def connect(self, tenant_id: int, websocket: WebSocket) -> None:
        await websocket.accept()
        async with self._lock:
            self._connections[tenant_id].add(websocket)

    async def disconnect(self, tenant_id: int, websocket: WebSocket) -> None:
        async with self._lock:
            self._connections[tenant_id].discard(websocket)

    async def publish(self, tenant_id: int, event: str, data: dict) -> None:
        message = {"event": event, "data": data}
        for socket in list(self._connections[tenant_id]):
            try:
                await socket.send_json(message)
            except Exception:
                await self.disconnect(tenant_id, socket)


manager = ConnectionManager()
