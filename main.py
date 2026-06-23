"""
MAIN FastAPI APPLICATION - FINAL VERSION
=======================================
Enterprise AI Resume Generator API

Features:
- FastAPI endpoints
- JWT Bearer Authentication
- Swagger Authorize support
- Multi-agent resume generation
- Structured JSON response
- Automatic final Resume.docx generation
"""

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from datetime import datetime
import logging
from pathlib import Path
import re

from docx import Document

from models import (
    UserProfileInput,
    TokenRequest,
    TokenResponse
)

from auth import (
    create_access_token,
    verify_token,
    get_user_from_token,
    AuditLogger
)

from orchestrator import ResumeOrchestrator


# ============================================================================
# SETUP
# ============================================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

app = FastAPI(
    title="Enterprise AI Resume Generator",
    description="Generate professional, ATS-optimized resumes using multi-agent AI",
    version="1.0.0"
)

orchestrator = ResumeOrchestrator()
security = HTTPBearer()

OUTPUT_DIR = Path("outputs")
OUTPUT_DIR.mkdir(exist_ok=True)


# ============================================================================
# MIDDLEWARE
# ============================================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def safe_filename(name: str) -> str:
    """Create a safe filename from user name."""
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "_", name.strip())
    return cleaned or "resume"


def create_resume_docx(resume_text: str, user_name: str, request_id: str) -> str:
    """Generate a DOCX resume from resume_text and return file path."""

    file_name = f"{safe_filename(user_name)}_Resume_{request_id[:8]}.docx"
    file_path = OUTPUT_DIR / file_name

    doc = Document()

    lines = resume_text.splitlines()

    for line in lines:
        clean_line = line.strip()

        if not clean_line:
            doc.add_paragraph("")
            continue

        if clean_line.isupper() and len(clean_line) < 80:
            doc.add_heading(clean_line, level=1)
        elif set(clean_line) == {"-"}:
            continue
        elif clean_line.startswith("•"):
            doc.add_paragraph(clean_line.replace("•", "").strip(), style="List Bullet")
        else:
            doc.add_paragraph(clean_line)

    doc.save(file_path)

    return str(file_path)


# ============================================================================
# AUTH DEPENDENCY
# ============================================================================

def get_token_from_header(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> str:
    """
    Extract and validate JWT token from Authorization header.
    Swagger Authorize button sends:
    Authorization: Bearer <token>
    """

    token = credentials.credentials

    try:
        verify_token(token)
    except HTTPException:
        raise

    return token


# ============================================================================
# HEALTH ENDPOINT
# ============================================================================

@app.get("/health")
def health_check():
    logger.info("Health check requested")

    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "Enterprise AI Resume Generator"
    }


# ============================================================================
# CUSTOM DOCUMENTATION
# ============================================================================

@app.get("/docs-custom")
def api_documentation():
    return {
        "service": "Enterprise AI Resume Generator",
        "version": "1.0.0",
        "documentation": {
            "authentication": {
                "description": "Use API key to get a token, then use token in protected requests",
                "steps": [
                    "1. Call POST /token with your API key",
                    "2. Copy the returned token",
                    "3. Click Authorize in Swagger",
                    "4. Paste only the token, not Bearer token",
                    "5. Call POST /generate"
                ]
            },
            "endpoints": {
                "POST /token": "Get authentication token",
                "POST /generate": "Generate resume and create DOCX file",
                "GET /download/{file_name}": "Download generated resume DOCX",
                "GET /health": "Health check"
            },
            "demo_api_keys": [
                "demo-key-12345",
                "test-key-67890"
            ]
        }
    }


# ============================================================================
# TOKEN ENDPOINT
# ============================================================================

@app.post("/token", response_model=TokenResponse, tags=["Authentication"])
def get_token(request: TokenRequest):
    logger.info("Token request received")

    AuditLogger.log_request(
        "unknown",
        "token_request",
        f"API Key: {request.api_key[:10]}..."
    )

    try:
        token, expires_in = create_access_token(request.api_key)

        logger.info("Token created successfully")

        return TokenResponse(
            token=token,
            expires_in=expires_in
        )

    except HTTPException as e:
        AuditLogger.log_error("unknown", "token_request", str(e.detail))
        raise


# ============================================================================
# RESUME GENERATION ENDPOINT
# ============================================================================

@app.post(
    "/generate",
    summary="Generate AI Resume",
    tags=["Resume Generation"]
)
def generate_resume(
    profile: UserProfileInput,
    token: str = Depends(get_token_from_header)
):
    user = get_user_from_token(token)

    logger.info(f"Resume generation request from {user}: {profile.name}")

    AuditLogger.log_request(
        user,
        "resume_generation",
        f"User: {profile.name}, Target: {profile.target_role}"
    )

    try:
        response = orchestrator.generate_resume(profile, user)

        logger.info(f"Resume generation successful for {profile.name}")

        AuditLogger.log_request(
            user,
            "resume_generation_success",
            f"Quality Score: {response.overall_quality_score}"
        )

        response_dict = response.model_dump(mode="json")

        request_id = response_dict.get("request_id", "resume")
        resume_text = response_dict.get("resume_text", "")

        if resume_text:
            docx_path = create_resume_docx(
                resume_text=resume_text,
                user_name=profile.name,
                request_id=request_id
            )

            response_dict["docx_file"] = docx_path
            response_dict["download_url"] = f"/download/{Path(docx_path).name}"

            logger.info(f"DOCX resume generated: {docx_path}")

        return response_dict

    except Exception as e:
        error_msg = str(e)

        logger.error(f"Resume generation error: {error_msg}")

        AuditLogger.log_error(
            user,
            "resume_generation",
            error_msg
        )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Resume generation failed: {error_msg}"
        )


# ============================================================================
# DOWNLOAD ENDPOINT
# ============================================================================

@app.get("/download/{file_name}", tags=["Resume Generation"])
def download_resume(
    file_name: str,
    token: str = Depends(get_token_from_header)
):
    """Download generated DOCX resume."""

    file_path = OUTPUT_DIR / file_name

    if not file_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume file not found"
        )

    return FileResponse(
        path=file_path,
        filename=file_name,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": str(exc.detail),
            "error_code": "HTTP_ERROR",
            "details": None,
            "timestamp": datetime.utcnow().isoformat()
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    logger.error(f"Unexpected error: {str(exc)}")

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Internal server error",
            "error_code": "INTERNAL_ERROR",
            "details": {
                "type": type(exc).__name__
            },
            "timestamp": datetime.utcnow().isoformat()
        }
    )


# ============================================================================
# STARTUP / SHUTDOWN EVENTS
# ============================================================================

@app.on_event("startup")
async def startup_event():
    logger.info("=" * 60)
    logger.info("Enterprise AI Resume Generator API Starting")
    logger.info("=" * 60)
    logger.info("✓ Orchestrator initialized with 4 agents")
    logger.info("✓ Authentication system ready")
    logger.info("✓ API endpoints available")
    logger.info("✓ DOCX resume generation enabled")
    logger.info(f"✓ Timestamp: {datetime.utcnow().isoformat()}")
    logger.info("")
    logger.info("Available Endpoints:")
    logger.info("  - GET  /health")
    logger.info("  - GET  /docs")
    logger.info("  - GET  /docs-custom")
    logger.info("  - POST /token")
    logger.info("  - POST /generate")
    logger.info("  - GET  /download/{file_name}")
    logger.info("")
    logger.info("Demo API Keys:")
    logger.info("  - demo-key-12345")
    logger.info("  - test-key-67890")
    logger.info("=" * 60)


@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Enterprise AI Resume Generator API Shutting Down")


# ============================================================================
# ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
