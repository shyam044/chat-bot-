# main.py
import os
import google.generativeai as genai
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

# Initialize FastAPI
app = FastAPI(
    title="Free Chatbot API",
    description="Unlimited chatbot powered by Google Gemini",
    version="1.0.0"
)

# Add CORS middleware to allow your website to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Change to your domain in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure Gemini
genai.configure(api_key=API_KEY)
model = genai.GenerativeModel('gemini-2.5-pro')

@app.get("/")
async def home():
    return {"message": "Chatbot API is running!"}

@app.websocket("/ws/chat")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time chat
    """
    await websocket.accept()
    chat = model.start_chat(history=[])
    
    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            
            if data.lower() == "exit":
                await websocket.send_text("Goodbye! Chat ended.")
                break
            
            # Send to Gemini and get response
            try:
                response = chat.send_message(data, stream=True)
                full_response = ""
                
                # Stream the response back
                for chunk in response:
                    full_response += chunk.text
                    await websocket.send_text(chunk.text)
                
            except Exception as e:
                await websocket.send_text(f"Error: {str(e)}")
                
    except WebSocketDisconnect:
        print("Client disconnected")
    finally:
        await websocket.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
