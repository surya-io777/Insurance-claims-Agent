"""
Insurance Claims Assistant - Frontend Web Application

Professional web interface for insurance agents to process claims using AI assistance.
"""
import os
import json
import logging
import secrets
from typing import Dict, Optional
from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware
from dotenv import load_dotenv
import boto3

from auth import get_current_user

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Insurance Claims Assistant")

app.add_middleware(
    SessionMiddleware, 
    secret_key=secrets.token_urlsafe(32),
    max_age=3600
)

cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:8000,http://127.0.0.1:8000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

AWS_REGION = os.getenv("AWS_REGION", "us-west-2")
AGENT_ARN = os.getenv("AGENT_ARN")

if not AGENT_ARN:
    logger.error("AGENT_ARN environment variable is not set")
    raise ValueError("AGENT_ARN environment variable is required")

class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.session_ids: Dict[str, str] = {}

    async def connect(self, websocket: WebSocket, client_id: str):
        await websocket.accept()
        self.active_connections[client_id] = websocket
        self.session_ids[client_id] = None

    def disconnect(self, client_id: str):
        if client_id in self.active_connections:
            del self.active_connections[client_id]
        if client_id in self.session_ids:
            del self.session_ids[client_id]

    async def send_message(self, message: str, client_id: str):
        if client_id in self.active_connections:
            await self.active_connections[client_id].send_text(message)

    def get_session_id(self, client_id: str) -> Optional[str]:
        return self.session_ids.get(client_id)

    def set_session_id(self, client_id: str, session_id: str):
        self.session_ids[client_id] = session_id

manager = ConnectionManager()

def parse_streaming_response(content):
    """Parse streaming response from Bedrock AgentCore"""
    try:
        lines = content.strip().split('\n')
        final_response = ""
        
        for line in reversed(lines):
            line = line.strip()
            if not line:
                continue
                
            try:
                if line.startswith('{') and line.endswith('}'):
                    json_data = json.loads(line)
                elif line.startswith('data: '):
                    json_str = line[6:].strip()
                    if not json_str:
                        continue
                    json_data = json.loads(json_str)
                else:
                    continue
                
                if isinstance(json_data, dict):
                    if json_data.get('type') == 'complete' and 'final_response' in json_data:
                        final_response = json_data['final_response']
                        break
                    elif 'message' in json_data:
                        message = json_data['message']
                        if isinstance(message, dict) and 'content' in message:
                            content_list = message['content']
                            if isinstance(content_list, list):
                                text_parts = [item['text'] for item in content_list if isinstance(item, dict) and 'text' in item]
                                if text_parts and len(' '.join(text_parts)) > 200:
                                    final_response = ' '.join(text_parts)
                                    break
            except:
                continue
        
        return final_response if final_response else "No response content found"
    except Exception as e:
        logger.error(f"Error parsing streaming response: {str(e)}")
        return f"Error parsing response: {str(e)}"

@app.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    """WebSocket endpoint for real-time chat"""
    await manager.connect(websocket, client_id)
    
    try:
        agentcore_client = boto3.Session(region_name=AWS_REGION).client('bedrock-agentcore')
        
        while True:
            data = await websocket.receive_text()
            user_message = data.strip()
            
            if not user_message:
                await manager.send_message(json.dumps({"error": "Empty message"}), client_id)
                continue
            
            try:
                session_id = manager.get_session_id(client_id)
                
                if session_id is None:
                    boto3_response = agentcore_client.invoke_agent_runtime(
                        agentRuntimeArn=AGENT_ARN,
                        qualifier="DEFAULT",
                        payload=json.dumps({"prompt": user_message})
                    )
                else:
                    boto3_response = agentcore_client.invoke_agent_runtime(
                        agentRuntimeArn=AGENT_ARN,
                        qualifier="DEFAULT",
                        payload=json.dumps({"prompt": user_message}),
                        runtimeSessionId=session_id
                    )
                
                if isinstance(boto3_response, dict) and 'runtimeSessionId' in boto3_response:
                    manager.set_session_id(client_id, boto3_response['runtimeSessionId'])
                
                if isinstance(boto3_response, dict) and "response" in boto3_response:
                    response_stream = boto3_response["response"]
                    if hasattr(response_stream, 'read'):
                        content = response_stream.read()
                        if isinstance(content, bytes):
                            content = content.decode('utf-8')
                        
                        final_response_text = parse_streaming_response(content)
                        
                        await manager.send_message(json.dumps({
                            "response": final_response_text,
                            "sessionId": manager.get_session_id(client_id),
                            "complete": True
                        }), client_id)
                
            except Exception as e:
                logger.error(f'Error processing request: {str(e)}')
                await manager.send_message(json.dumps({'error': f'Error: {str(e)}'}), client_id)
    
    except WebSocketDisconnect:
        manager.disconnect(client_id)
    except Exception as e:
        logger.error(f'WebSocket error: {str(e)}')
        manager.disconnect(client_id)

@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    """Root endpoint"""
    user = await get_current_user(request)
    if not user:
        return RedirectResponse(url="/simple-login")
    return templates.TemplateResponse("chat.html", {"request": request, "user": user})

@app.get("/simple-login", response_class=HTMLResponse)
async def simple_login_page(request: Request):
    """Simple login page"""
    user = await get_current_user(request)
    if user:
        return RedirectResponse(url="/")
    
    csrf_token = secrets.token_urlsafe(32)
    request.session["csrf_token"] = csrf_token
    
    return templates.TemplateResponse("simple_login.html", {"request": request, "csrf_token": csrf_token})

@app.post("/simple-login")
async def simple_login_submit(request: Request, username: str = Form(...), password: str = Form(...), csrf_token: str = Form(...)):
    """Process simple login"""
    session_csrf_token = request.session.get("csrf_token")
    if not session_csrf_token or csrf_token != session_csrf_token:
        raise HTTPException(status_code=403, detail="Invalid CSRF token")
    
    request.session.pop("csrf_token", None)
    
    request.session["user"] = {
        "sub": "agent-" + username,
        "email": username,
        "name": username,
        "access_token": "demo-token",
        "id_token": "demo-token"
    }
    
    return RedirectResponse(url="/", status_code=303)

@app.get("/logout")
async def logout(request: Request):
    """Logout endpoint"""
    request.session.clear()
    response = RedirectResponse(url="/simple-login")
    response.delete_cookie("access_token")
    response.delete_cookie("simple_user")
    return response

if __name__ == "__main__":
    import uvicorn
    host = os.getenv("HOST", "127.0.0.1")
    uvicorn.run("main:app", host=host, port=8000, reload=True)
