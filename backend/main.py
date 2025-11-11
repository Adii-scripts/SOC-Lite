from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import asyncio
import json
from datetime import datetime, timedelta
from typing import List, Optional

from database import engine, get_db
from models import Base
from services.detection_engine import DetectionEngine
from services.websocket_manager import WebSocketManager
from services.redis_service import RedisService
from routes import events, alerts, blocks


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # Start background tasks
    redis_service = RedisService()
    await redis_service.start_auto_unblock_scheduler()
    
    yield
    
    # Shutdown
    await redis_service.close()


app = FastAPI(
    title="SoC Lite API",
    description="Real-Time Threat Intelligence Backend",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global instances
websocket_manager = WebSocketManager()
detection_engine = DetectionEngine()
redis_service = RedisService()

# Include routers
app.include_router(events.router, prefix="/api")
app.include_router(alerts.router, prefix="/api")
app.include_router(blocks.router, prefix="/api")


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket_manager.connect(websocket)
    try:
        while True:
            # Keep connection alive
            await websocket.receive_text()
    except WebSocketDisconnect:
        websocket_manager.disconnect(websocket)


@app.get("/")
async def root():
    return {"message": "SoC Lite API is running"}


@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.utcnow()}


# Dependency injection
app.dependency_overrides[WebSocketManager] = lambda: websocket_manager
app.dependency_overrides[DetectionEngine] = lambda: detection_engine
app.dependency_overrides[RedisService] = lambda: redis_service