from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import RedirectResponse
from supabase import Client
from datetime import datetime
import secrets

from ..dependencies import get_current_user, get_supabase, CurrentUser
from ..models import GitHubConnectResponse, GitHubCallbackResponse
from ..services import get_github_auth_url, exchange_code_for_token, get_github_user, encrypt_token
from ..config import get_settings

router = APIRouter(prefix="/v1/integrations/github", tags=["github"])

# Store state tokens temporarily (in production, use Redis or DB)
_state_tokens: dict = {}


@router.post("/connect", response_model=GitHubConnectResponse)
async def github_connect(
    current_user: CurrentUser = Depends(get_current_user)
) -> GitHubConnectResponse:
    """
    Start GitHub OAuth flow.
    
    Returns the auth_url to redirect the user to for GitHub authorization.
    """
    # Generate state token for CSRF protection
    state = secrets.token_urlsafe(32)
    _state_tokens[state] = {
        "user_id": current_user.user_id,
        "created_at": datetime.utcnow()
    }
    
    auth_url = get_github_auth_url(state=state)
    
    return GitHubConnectResponse(auth_url=auth_url)


@router.get("/callback")
async def github_callback(
    code: str = Query(..., description="Authorization code from GitHub"),
    state: str = Query("", description="State parameter for CSRF protection"),
    supabase: Client = Depends(get_supabase)
):
    """
    Handle GitHub OAuth callback.
    
    Exchanges the authorization code for an access token and stores it
    in profiles.api_keys jsonb column.
    """
    settings = get_settings()
    
    # Validate state if provided
    user_id = None
    if state and state in _state_tokens:
        user_id = _state_tokens[state]["user_id"]
        del _state_tokens[state]
    elif settings.dev_mode:
        # In dev mode, allow callback without state for testing
        pass
    
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired state parameter. Please try connecting again."
        )
    
    try:
        # Exchange code for access token
        access_token = await exchange_code_for_token(code)
        
        # Get GitHub user info
        github_user = await get_github_user(access_token)
        
        # Encrypt the token
        encrypted_token = encrypt_token(access_token)
        
        # Get current api_keys from profiles
        profile_response = supabase.table("profiles").select("api_keys").eq(
            "id", user_id
        ).execute()
        
        current_api_keys = {}
        if profile_response.data and len(profile_response.data) > 0:
            current_api_keys = profile_response.data[0].get("api_keys") or {}
        
        # Update github entry in api_keys
        current_api_keys["github"] = {
            "token_encrypted": encrypted_token,
            "status": "connected",
            "external_user_id": str(github_user["id"]),
            "scopes": ["read:user", "repo"],
            "connected_at": datetime.utcnow().isoformat()
        }
        
        # Update profiles table with api_keys and github_username
        supabase.table("profiles").update({
            "api_keys": current_api_keys,
            "github_username": github_user.get("login"),
            "updated_at": datetime.utcnow().isoformat()
        }).eq("id", user_id).execute()
        
        # Redirect to frontend with success
        redirect_url = f"{settings.frontend_url}/settings?github=connected"
        return RedirectResponse(url=redirect_url)
        
    except Exception as e:
        # Redirect to frontend with error
        redirect_url = f"{settings.frontend_url}/settings?github=error&message={str(e)}"
        return RedirectResponse(url=redirect_url)
