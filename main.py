from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from typing import Dict
import uvicorn
import json

app = FastAPI()

# Подключенные пользователи
connected_users: Dict[str, WebSocket] = {}

@app.get("/")
async def root():
    return {"status": "server running"}

@app.websocket("/ws/{username}")
async def websocket_endpoint(websocket: WebSocket, username: str):
    await websocket.accept()

    connected_users[username] = websocket

    print(f"{username} connected")

    try:
        while True:
            data = await websocket.receive_text()

            message = json.loads(data)

            recipient = message["to"]

            if recipient in connected_users:

                await connected_users[recipient].send_text(
                    json.dumps({
                        "from": username,
                        "message": message["message"]
                    })
                )

    except WebSocketDisconnect:

        print(f"{username} disconnected")

        if username in connected_users:
            del connected_users[username]

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)