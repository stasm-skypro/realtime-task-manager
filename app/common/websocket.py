"""
Абстрактный слой для управления WebSocket-подключениями и рассылки событий в реальном времени.
"""

from fastapi import WebSocket
from starlette.websockets import WebSocketDisconnect


class ModelConnectionManager:
    """
    Управляет активными WebSocket-подключениями и рассылает им события.
    """

    def __init__(self) -> None:
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket) -> None:
        """
        Устанавливает новое WebSocket-соединение.
        """
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket) -> None:
        """
        Разрывает WebSocket-соединение.
        """
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: dict) -> None:
        """
        Отправляет сообщение всем подключенным клиентам.
        """
        for connection in self.active_connections.copy():
            try:
                await connection.send_json(message)
            except WebSocketDisconnect:
                self.disconnect(connection)
