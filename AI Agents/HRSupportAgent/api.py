"""
Production-ready FastAPI web API for HR Support Agent
Provides REST API endpoints for the conversational AI agent
"""

import os
import time
import logging
from datetime import datetime
from typing import Optional, Dict, Any, List
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
import uvicorn

from hrSupportAgent import HRSupportAgent

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('hr_support.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Global agent instances (session-based)
agents: Dict[str, HRSupportAgent] = {}

# Configuration
MAX_SESSION_AGE = 3600  # 1 hour in seconds
API_VERSION = "v1"
ENVIRONMENT = os.getenv("ENVIRONMENT", "production")


# Request/Response Models
class MessageRequest(BaseModel):
    """Request model for employee message"""
    message: str = Field(..., min_length=1, max_length=2000, description="Employee message")
    employee_id: Optional[str] = Field(None, description="Optional employee ID for personalization")
    session_id: Optional[str] = Field(None, description="Optional session ID to maintain conversation")


class MessageResponse(BaseModel):
    """Response model for agent response"""
    response: str = Field(..., description="Agent's response")
    session_id: str = Field(..., description="Session ID for this conversation")
    metrics: Dict[str, Any] = Field(..., description="Session metrics")
    latency_ms: float = Field(..., description="Response latency in milliseconds")
    escalation_triggered: bool = Field(False, description="Whether human HR escalation was triggered")
    had_pii: bool = Field(False, description="Whether PII was detected and masked")


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    timestamp: str
    version: str
    environment: str


class MetricsResponse(BaseModel):
    """Metrics response"""
    session_id: str
    metrics: Dict[str, Any]


# FastAPI app with lifespan management
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifespan"""
    logger.info("Starting HR Support API...")
    logger.info(f"Environment: {ENVIRONMENT}")
    logger.info(f"API Version: {API_VERSION}")
    yield
    logger.info("Shutting down HR Support API...")


app = FastAPI(
    title="HR Support API",
    description="Production-ready API for HR Support AI Agent with Unified.to HRIS integration",
    version=API_VERSION,
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("ALLOWED_ORIGINS", "*").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Trusted hosts middleware (production)
if ENVIRONMENT == "production":
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=os.getenv("TRUSTED_HOSTS", "*").split(",")
    )


def get_agent(session_id: str) -> HRSupportAgent:
    """Get or create agent instance for session"""
    if session_id not in agents:
        agents[session_id] = HRSupportAgent()
        logger.info(f"Created new agent session: {session_id}")
    return agents[session_id]


def cleanup_old_sessions():
    """Clean up old sessions (basic implementation - in production, use Redis or similar)"""
    # In production, implement proper session management with TTL
    pass


@app.get("/", response_model=Dict[str, str])
async def root():
    """Root endpoint"""
    return {
        "message": "HR Support API",
        "version": API_VERSION,
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        timestamp=datetime.utcnow().isoformat(),
        version=API_VERSION,
        environment=ENVIRONMENT
    )


@app.post(f"/{API_VERSION}/chat", response_model=MessageResponse)
async def chat(request: MessageRequest):
    """
    Process employee message and return agent response
    
    - **message**: Employee's message/query
    - **employee_id**: Optional employee ID for personalization
    - **session_id**: Optional session ID to maintain conversation context
    """
    try:
        start_time = time.time()
        
        # Log incoming request
        logger.info("="*80)
        logger.info("📥 INCOMING REQUEST:")
        logger.info(f"  Message: {request.message}")
        logger.info(f"  Employee ID: {request.employee_id}")
        logger.info(f"  Session ID: {request.session_id}")
        logger.info("="*80)
        
        # Generate session ID if not provided
        session_id = request.session_id or f"session_{int(time.time())}_{hash(request.message) % 10000}"
        
        # Get or create agent for this session
        agent = get_agent(session_id)
        
        # Process message
        result = agent.process_employee_message(
            message=request.message,
            employee_id=request.employee_id
        )
        
        latency_ms = (time.time() - start_time) * 1000
        
        # Log outgoing response
        logger.info("📤 OUTGOING RESPONSE:")
        logger.info(f"  Session: {session_id}")
        logger.info(f"  Response Length: {len(result.get('response', ''))} chars")
        logger.info(f"  Latency: {latency_ms:.2f}ms")
        logger.info(f"  Tools Called: {len(result.get('tool_results', []))}")
        logger.info(f"  Escalation: {result.get('escalation_triggered', False)}")
        logger.info(f"  PII Detected: {result.get('had_pii', False)}")
        if result.get('tool_results'):
            logger.info("  Tools Used:")
            for tool in result.get('tool_results', []):
                logger.info(f"    - {tool.get('tool')}")
        logger.info("="*80)
        
        logger.info(
            f"Processed message | Session: {session_id} | "
            f"Latency: {latency_ms:.2f}ms | "
            f"Escalation: {result.get('escalation_triggered', False)}"
        )
        
        return MessageResponse(
            response=result.get("response", "I apologize, but I encountered an error processing your request."),
            session_id=session_id,
            metrics=result.get("metrics", {}),
            latency_ms=round(latency_ms, 2),
            escalation_triggered=result.get("escalation_triggered", False),
            had_pii=result.get("had_pii", False)
        )
        
    except Exception as e:
        logger.error(f"Error processing message: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@app.get(f"/{API_VERSION}/metrics/{{session_id}}", response_model=MetricsResponse)
async def get_metrics(session_id: str):
    """Get metrics for a specific session"""
    if session_id not in agents:
        raise HTTPException(status_code=404, detail="Session not found")
    
    agent = agents[session_id]
    return MetricsResponse(
        session_id=session_id,
        metrics=agent.metrics
    )


@app.post(f"/{API_VERSION}/session/{{session_id}}/reset")
async def reset_session(session_id: str):
    """Reset a conversation session"""
    if session_id not in agents:
        raise HTTPException(status_code=404, detail="Session not found")
    
    agents[session_id].reset_conversation()
    logger.info(f"Reset session: {session_id}")
    return {"message": "Session reset successfully", "session_id": session_id}


@app.delete(f"/{API_VERSION}/session/{{session_id}}")
async def delete_session(session_id: str):
    """Delete a session"""
    if session_id not in agents:
        raise HTTPException(status_code=404, detail="Session not found")
    
    del agents[session_id]
    logger.info(f"Deleted session: {session_id}")
    return {"message": "Session deleted successfully"}


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler"""
    logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error", "detail": str(exc) if ENVIRONMENT == "development" else "An error occurred"}
    )


if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    host = os.getenv("HOST", "0.0.0.0")
    
    uvicorn.run(
        "api:app",
        host=host,
        port=port,
        reload=ENVIRONMENT == "development",
        log_level="info"
    )

