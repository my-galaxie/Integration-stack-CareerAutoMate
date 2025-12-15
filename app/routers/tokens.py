from fastapi import APIRouter, Depends, HTTPException, status
from supabase import Client
from datetime import datetime

from ..dependencies import get_current_user, get_supabase, CurrentUser
from ..models import TokenSaveRequest, TokenSaveResponse
from ..services import encrypt_token

router = APIRouter(prefix="/v1/integrations", tags=["tokens"])


@router.post("/tokens", response_model=TokenSaveResponse)
async def save_token(
    request: TokenSaveRequest,
    current_user: CurrentUser = Depends(get_current_user),
    supabase: Client = Depends(get_supabase)
) -> TokenSaveResponse:
    """
    Save a user-provided token (Gemini, LinkedIn, Naukri, Indeed, Gmail).
    
    The token is encrypted and stored in profiles.api_keys jsonb column.
    """
    try:
        # Encrypt the token
        encrypted_token = encrypt_token(request.token)
        
        # Get current api_keys from profiles
        profile_response = supabase.table("profiles").select("api_keys").eq(
            "id", current_user.user_id
        ).execute()
        
        current_api_keys = {}
        if profile_response.data and len(profile_response.data) > 0:
            current_api_keys = profile_response.data[0].get("api_keys") or {}
        
        # Update the provider entry
        current_api_keys[request.provider.value] = {
            "token_encrypted": encrypted_token,
            "status": "connected",
            "connected_at": datetime.utcnow().isoformat(),
            "expires_at": request.expires_at.isoformat() if request.expires_at else None
        }
        
        # Update profiles table
        supabase.table("profiles").update({
            "api_keys": current_api_keys,
            "updated_at": datetime.utcnow().isoformat()
        }).eq("id", current_user.user_id).execute()
        
        return TokenSaveResponse(status="saved")
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )
