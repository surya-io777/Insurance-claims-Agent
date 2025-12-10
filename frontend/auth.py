"""
Insurance Claims Frontend - Authentication Module
"""
import os
import logging
from typing import Optional, Dict, Any
from fastapi import Request

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def get_current_user(request: Request) -> Optional[Dict[str, Any]]:
    """Get the current authenticated user from session"""
    if "user" in request.session:
        return request.session["user"]
    
    simple_user = request.cookies.get("simple_user")
    if simple_user:
        return {"username": simple_user, "auth_type": "simple"}
    
    return None
