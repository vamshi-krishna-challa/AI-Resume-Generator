"""
AUTHENTICATION MODULE
=====================
Handles security and API key validation.

Enterprise Security Principles:
1. API Keys: Clients must have valid API key to make requests
2. JWT Tokens: Short-lived tokens prevent unauthorized access
3. Request Validation: Every request is checked before processing
4. Audit Trail: Know who accessed what and when
"""

import jwt
import os
from datetime import datetime, timedelta
from fastapi import HTTPException, status
from typing import Optional, Dict
import logging

logger = logging.getLogger(__name__)

# ============================================================================
# CONFIGURATION
# ============================================================================

# In production, these come from environment variables, not hardcoded!
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
ALGORITHM = "HS256"
TOKEN_EXPIRATION_MINUTES = 60

# Valid API keys (in production: database lookup)
VALID_API_KEYS = {
    "demo-key-12345": "Demo User",
    "test-key-67890": "Test User"
}


# ============================================================================
# TOKEN MANAGEMENT
# ============================================================================

def create_access_token(api_key: str) -> tuple[str, int]:
    """
    Create a JWT token for the API key
    
    Process:
    1. Verify the API key is valid
    2. Create a token that expires in TOKEN_EXPIRATION_MINUTES
    3. Return the token and expiration time
    
    Args:
        api_key: The API key provided by user
        
    Returns:
        (token, expires_in_seconds)
    """
    # Check if API key is valid
    if api_key not in VALID_API_KEYS:
        logger.warning(f"Invalid API key attempted: {api_key[:10]}...")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key"
        )
    
    # Create expiration time
    expires_at = datetime.utcnow() + timedelta(minutes=TOKEN_EXPIRATION_MINUTES)
    
    # Create payload (data inside the token)
    payload = {
        "api_key": api_key,
        "user": VALID_API_KEYS[api_key],
        "exp": expires_at,
        "iat": datetime.utcnow()
    }
    
    # Encode the token
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    
    expires_in = int((expires_at - datetime.utcnow()).total_seconds())
    
    logger.info(f"Token created for user: {VALID_API_KEYS[api_key]}")
    
    return token, expires_in


def verify_token(token: str) -> Dict[str, str]:
    """
    Verify that a token is valid and not expired
    
    Process:
    1. Decode the token using secret key
    2. Check if it's expired
    3. Return the payload if valid
    
    Args:
        token: JWT token to verify
        
    Returns:
        Dictionary with token payload
        
    Raises:
        HTTPException if token is invalid
    """
    try:
        # Decode token
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        
        # Check if API key is still valid
        api_key = payload.get("api_key")
        if api_key not in VALID_API_KEYS:
            logger.warning(f"Token with invalid API key: {api_key}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token references invalid API key"
            )
        
        logger.info(f"Token verified for user: {payload.get('user')}")
        return payload
        
    except jwt.ExpiredSignatureError:
        logger.warning("Expired token used")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired"
        )
    
    except jwt.InvalidTokenError:
        logger.warning("Invalid token format")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )


# ============================================================================
# AUTHORIZATION HELPERS
# ============================================================================

def get_user_from_token(token: str) -> str:
    """Extract username from a valid token"""
    payload = verify_token(token)
    return payload.get("user", "Unknown User")


def check_api_key_valid(api_key: str) -> bool:
    """Simple check if API key exists (used in dependencies)"""
    return api_key in VALID_API_KEYS


# ============================================================================
# AUDIT LOGGING
# ============================================================================

class AuditLogger:
    """Log all API requests for security auditing"""
    
    @staticmethod
    def log_request(user: str, action: str, details: str = ""):
        """Log an API request"""
        timestamp = datetime.utcnow().isoformat()
        log_message = f"[AUDIT] User: {user} | Action: {action} | Details: {details} | Time: {timestamp}"
        logger.info(log_message)
    
    @staticmethod
    def log_error(user: str, action: str, error: str):
        """Log a failed API request"""
        timestamp = datetime.utcnow().isoformat()
        log_message = f"[AUDIT-ERROR] User: {user} | Action: {action} | Error: {error} | Time: {timestamp}"
        logger.warning(log_message)
