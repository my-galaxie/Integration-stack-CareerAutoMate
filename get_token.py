"""
Login script to get Supabase JWT token for testing.
Run: python get_token.py

SETUP: Create a .env file or set environment variables:
  SUPABASE_URL=https://your-project.supabase.co
  SUPABASE_KEY=your-service-role-key
  JWT_SECRET=your-jwt-secret
"""
import httpx
import os
import jwt
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Get credentials from environment
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_KEY")
JWT_SECRET = os.getenv("JWT_SECRET")


def get_profiles():
    """Get all profiles from Supabase."""
    if not SUPABASE_URL or not SUPABASE_SERVICE_KEY:
        print("❌ Missing SUPABASE_URL or SUPABASE_KEY in environment!")
        return []
    
    response = httpx.get(
        f"{SUPABASE_URL}/rest/v1/profiles?select=id,full_name,github_username",
        headers={
            "apikey": SUPABASE_SERVICE_KEY,
            "Authorization": f"Bearer {SUPABASE_SERVICE_KEY}"
        }
    )
    return response.json()


def generate_token(user_id: str, email: str = "test@test.com"):
    """Generate a JWT token for testing."""
    if not JWT_SECRET:
        print("❌ Missing JWT_SECRET in environment!")
        return None
    
    payload = {
        "sub": user_id,
        "email": email,
        "role": "authenticated",
        "iat": datetime.utcnow(),
        "exp": datetime.utcnow() + timedelta(hours=24)
    }
    token = jwt.encode(payload, JWT_SECRET, algorithm="HS256")
    return token


def main():
    print("\n=== Get Bearer Token for Testing ===\n")
    
    # Check environment
    if not all([SUPABASE_URL, SUPABASE_SERVICE_KEY, JWT_SECRET]):
        print("❌ Missing required environment variables!")
        print("   Please set: SUPABASE_URL, SUPABASE_KEY, JWT_SECRET")
        print("   Either in .env file or as environment variables")
        return
    
    # Fetch existing profiles
    print("Fetching existing profiles from Supabase...")
    profiles = get_profiles()
    
    if not profiles:
        print("❌ No profiles found in database!")
        return
    
    print(f"\nFound {len(profiles)} profile(s):\n")
    for i, p in enumerate(profiles):
        print(f"  [{i+1}] {p.get('full_name', 'N/A')} - {p.get('id')}")
        if p.get('github_username'):
            print(f"      GitHub: {p.get('github_username')}")
    
    # Let user select
    print()
    choice = input(f"Select profile (1-{len(profiles)}): ")
    
    try:
        idx = int(choice) - 1
        selected = profiles[idx]
        user_id = selected['id']
        
        # Generate token
        token = generate_token(user_id)
        
        if token:
            print(f"\n✅ Token generated for: {selected.get('full_name', 'Unknown')}")
            print(f"   User ID: {user_id}")
            print(f"\n{'='*60}")
            print("Bearer Token (copy this for Postman):")
            print(f"{'='*60}")
            print(f"\nBearer {token}")
            print(f"\n{'='*60}")
            
            # Save to file
            with open("token.txt", "w") as f:
                f.write(f"Bearer {token}")
            print("\n📁 Token also saved to token.txt")
        
    except (ValueError, IndexError):
        print("❌ Invalid selection!")


if __name__ == "__main__":
    main()
