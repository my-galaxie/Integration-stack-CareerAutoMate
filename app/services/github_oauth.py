import httpx
from urllib.parse import urlencode
from typing import Optional, Tuple

from ..config import get_settings


GITHUB_AUTHORIZE_URL = "https://github.com/login/oauth/authorize"
GITHUB_TOKEN_URL = "https://github.com/login/oauth/access_token"
GITHUB_USER_URL = "https://api.github.com/user"


def get_github_auth_url(state: Optional[str] = None) -> str:
    """
    Generate GitHub OAuth authorization URL.
    
    Args:
        state: Optional state parameter for CSRF protection
        
    Returns:
        Authorization URL to redirect user to
    """
    settings = get_settings()
    
    params = {
        "client_id": settings.github_client_id,
        "redirect_uri": settings.github_redirect_uri,
        "scope": "read:user repo",
        "state": state or ""
    }
    
    return f"{GITHUB_AUTHORIZE_URL}?{urlencode(params)}"


async def exchange_code_for_token(code: str) -> str:
    """
    Exchange authorization code for access token.
    
    Args:
        code: Authorization code from GitHub callback
        
    Returns:
        Access token
        
    Raises:
        Exception if token exchange fails
    """
    settings = get_settings()
    
    async with httpx.AsyncClient() as client:
        response = await client.post(
            GITHUB_TOKEN_URL,
            data={
                "client_id": settings.github_client_id,
                "client_secret": settings.github_client_secret,
                "code": code,
                "redirect_uri": settings.github_redirect_uri
            },
            headers={"Accept": "application/json"}
        )
        
        data = response.json()
        
        if "error" in data:
            raise Exception(f"GitHub OAuth error: {data.get('error_description', data['error'])}")
        
        return data["access_token"]


async def get_github_user(access_token: str) -> dict:
    """
    Get GitHub user info using access token.
    
    Args:
        access_token: GitHub access token
        
    Returns:
        User info dict with id, login, name, email, etc.
    """
    async with httpx.AsyncClient() as client:
        response = await client.get(
            GITHUB_USER_URL,
            headers={
                "Authorization": f"Bearer {access_token}",
                "Accept": "application/vnd.github.v3+json"
            }
        )
        
        if response.status_code != 200:
            raise Exception(f"Failed to get GitHub user: {response.text}")
        
        return response.json()
