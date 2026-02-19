import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Response
from core.chatbot import bot
from config import HOST, PORT
import uvicorn


app = FastAPI(title="University Chatbot WebSocket")

@app.get("/chatbot-widget.js")
def serve_widget():
    with open("./js/chatbot-widget.js", "r", encoding="utf-8") as f:
        js_content = f.read()
    return Response(content=js_content, media_type="application/javascript")

@app.websocket("/ws/chat")
async def websocket_chat(ws: WebSocket):
    await ws.accept()
    try:
        while True:
            data = await ws.receive_json()
            question = data.get("question", "")
            if not question:
                continue

            try:
                answer = bot.ask(question)
                await ws.send_text(answer)
            except Exception as e:
                print(f"Error processing question: {e}")
                await ws.send_text("<p>Sorry, the server encountered an error processing your request.</p>")

    except WebSocketDisconnect:
        print("Client disconnected")


if __name__ == "__main__":
    uvicorn.run(app, host=HOST, port=PORT)