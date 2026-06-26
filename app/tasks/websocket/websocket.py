"""
Локальный модуль WebSocket-подключений для обновлений задач в реальном времени.
"""

from fastapi import WebSocket
from starlette.websockets import WebSocketDisconnect


class TaskConnectionManager:
    """
    Хранит активные WebSocket-подключения и рассылает им события по задачам.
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


task_ws_manager = TaskConnectionManager()
