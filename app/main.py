from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from .routers import integrations_router, github_router, tokens_router
from .config import get_settings

# Create FastAPI app
app = FastAPI(
    title="Integrations Stack",
    description="OAuth and user tokens management for AI Career Platform",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
settings = get_settings()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if settings.dev_mode else [settings.frontend_url],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(integrations_router)
app.include_router(github_router)
app.include_router(tokens_router)


# Debug endpoint
from .dependencies import get_current_user, get_supabase, CurrentUser
from fastapi import Depends

@app.get("/debug/me")
async def debug_me(
    current_user: CurrentUser = Depends(get_current_user),
    supabase = Depends(get_supabase)
):
    """Debug: Check current user and their profile."""
    profile = supabase.table("profiles").select("*").eq("id", current_user.user_id).execute()
    return {
        "user_id_from_token": current_user.user_id,
        "profile_found": len(profile.data) > 0,
        "profile": profile.data[0] if profile.data else None
    }


@app.get("/")
async def root():
    """Health check endpoint."""
    return {"status": "healthy", "service": "integrations-stack"}


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}


# For AWS Lambda (Mangum adapter)
from mangum import Mangum
handler = Mangum(app)
