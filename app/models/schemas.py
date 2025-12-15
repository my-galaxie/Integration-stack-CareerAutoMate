from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class ProviderEnum(str, Enum):
    """Supported integration providers."""
    GITHUB = "github"
    GEMINI = "gemini"
    LINKEDIN = "linkedin"
    NAUKRI = "naukri"
    INDEED = "indeed"
    GMAIL = "gmail"


class IntegrationStatus(str, Enum):
    """Integration status values."""
    CONNECTED = "connected"
    REVOKED = "revoked"
    EXPIRED = "expired"


# Request Models

class TokenSaveRequest(BaseModel):
    """Request to save a user-provided token (Gemini, LinkedIn, etc.)."""
    provider: ProviderEnum
    token: str
    expires_at: Optional[datetime] = None


# Response Models

class IntegrationResponse(BaseModel):
    """Single integration status."""
    provider: str
    status: str
    external_user_id: Optional[str] = None
    connected_at: Optional[datetime] = None
    scopes: Optional[List[str]] = None


class IntegrationsListResponse(BaseModel):
    """List of all integrations."""
    integrations: List[IntegrationResponse]


class GitHubConnectResponse(BaseModel):
    """Response from GitHub connect endpoint."""
    auth_url: str


class GitHubCallbackResponse(BaseModel):
    """Response from GitHub callback endpoint."""
    status: str
    message: Optional[str] = None


class TokenSaveResponse(BaseModel):
    """Response from token save endpoint."""
    status: str


class RevokeResponse(BaseModel):
    """Response from revoke endpoint."""
    status: str


class ErrorResponse(BaseModel):
    """Standard error response."""
    detail: str
