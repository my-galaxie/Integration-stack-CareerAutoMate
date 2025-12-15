from fastapi import APIRouter, Depends, HTTPException, status
from supabase import Client
from typing import List

from ..dependencies import get_current_user, get_supabase, CurrentUser
from ..models import IntegrationsListResponse, IntegrationResponse, RevokeResponse, ProviderEnum

router = APIRouter(prefix="/v1/integrations", tags=["integrations"])


@router.get("", response_model=IntegrationsListResponse)
async def list_integrations(
    current_user: CurrentUser = Depends(get_current_user),
    supabase: Client = Depends(get_supabase)
) -> IntegrationsListResponse:
    """
    List all integrations for the current user.
    
    Reads from profiles.api_keys jsonb column.
    """
    try:
        # Fetch user profile with api_keys
        response = supabase.table("profiles").select("api_keys, github_username").eq(
            "id", current_user.user_id
        ).execute()
        
        integrations = []
        
        if response.data and len(response.data) > 0:
            api_keys = response.data[0].get("api_keys") or {}
            github_username = response.data[0].get("github_username")
            
            # Build integrations list from api_keys
            for provider, data in api_keys.items():
                if isinstance(data, dict):
                    integrations.append(IntegrationResponse(
                        provider=provider,
                        status=data.get("status", "connected"),
                        external_user_id=data.get("external_user_id"),
                        connected_at=data.get("connected_at"),
                        scopes=data.get("scopes")
                    ))
            
            # If github_username exists but not in api_keys, add it
            if github_username and "github" not in api_keys:
                integrations.append(IntegrationResponse(
                    provider="github",
                    status="connected",
                    external_user_id=github_username
                ))
        
        return IntegrationsListResponse(integrations=integrations)
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.delete("/{provider}", response_model=RevokeResponse)
async def revoke_integration(
    provider: ProviderEnum,
    current_user: CurrentUser = Depends(get_current_user),
    supabase: Client = Depends(get_supabase)
) -> RevokeResponse:
    """
    Revoke an integration for the current user.
    
    Removes the provider from profiles.api_keys.
    """
    try:
        from datetime import datetime
        
        # Get current api_keys
        response = supabase.table("profiles").select("api_keys").eq(
            "id", current_user.user_id
        ).execute()
        
        if not response.data or len(response.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Profile not found"
            )
        
        current_api_keys = response.data[0].get("api_keys") or {}
        
        # Mark as revoked instead of deleting (keep history)
        if provider.value in current_api_keys:
            current_api_keys[provider.value]["status"] = "revoked"
            current_api_keys[provider.value]["revoked_at"] = datetime.utcnow().isoformat()
            # Remove the encrypted token for security
            current_api_keys[provider.value].pop("token_encrypted", None)
        
        # Update for github - also clear github_username
        update_data = {
            "api_keys": current_api_keys,
            "updated_at": datetime.utcnow().isoformat()
        }
        
        if provider.value == "github":
            update_data["github_username"] = None
        
        supabase.table("profiles").update(update_data).eq(
            "id", current_user.user_id
        ).execute()
        
        return RevokeResponse(status="revoked")
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )
