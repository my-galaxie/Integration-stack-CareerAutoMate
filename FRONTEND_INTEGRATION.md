# Integrations Stack - Frontend Integration Guide

## Overview

The Integrations Stack manages OAuth connections and API token storage for the AI Career Automation Platform. Frontend developers use this API to:

1. Allow users to connect their GitHub account
2. Save user-provided API keys (Gemini, LinkedIn, etc.)
3. Display connected integrations
4. Allow users to revoke integrations

---

## Base URL

**Production:**
```
https://1zhm9ko7t2.execute-api.ap-south-1.amazonaws.com/Prod
```

**Local Development:**
```
http://localhost:8000
```

---

## Authentication

All endpoints (except `/health`) require a valid JWT token in the Authorization header.

```http
Authorization: Bearer <supabase_jwt_token>
```

The JWT token is obtained from Supabase Auth after user login.

### Example (JavaScript/Fetch):
```javascript
const response = await fetch(`${BASE_URL}/v1/integrations`, {
  headers: {
    'Authorization': `Bearer ${supabaseSession.access_token}`
  }
});
```

---

## Endpoints

---

### 1. Health Check

**Request:**
```http
GET /health
```

**Response:**
```json
{
  "status": "healthy"
}
```

---

### 2. List Integrations

Get all connected integrations for the current user.

**Request:**
```http
GET /v1/integrations
Authorization: Bearer <jwt_token>
```

**Response:**
```json
{
  "integrations": [
    {
      "provider": "github",
      "status": "connected",
      "external_user_id": "12345678",
      "connected_at": "2024-12-15T16:30:00.000000",
      "scopes": ["read:user", "repo"]
    }
  ]
}
```

---

### 3. Connect GitHub (Start OAuth)

**Request:**
```http
POST /v1/integrations/github/connect
Authorization: Bearer <jwt_token>
```

**Response:**
```json
{
  "auth_url": "https://github.com/login/oauth/authorize?client_id=...&state=..."
}
```

**Frontend Usage:**
```javascript
const response = await fetch(`${BASE_URL}/v1/integrations/github/connect`, {
  method: 'POST',
  headers: { 'Authorization': `Bearer ${session.access_token}` }
});
const { auth_url } = await response.json();
window.location.href = auth_url;
```

---

### 4. GitHub OAuth Callback

**Called by GitHub, not by frontend directly.**

After authorization, GitHub redirects to this callback URL. Backend exchanges code for token and redirects to frontend:
- Success: `{FRONTEND_URL}/settings?github=connected`
- Error: `{FRONTEND_URL}/settings?github=error&message=<error>`

---

### 5. Save Token

Save a user-provided API token (Gemini, LinkedIn, etc.).

**Request:**
```http
POST /v1/integrations/tokens
Authorization: Bearer <jwt_token>
Content-Type: application/json
```

**Request Body:**
```json
{
  "provider": "gemini",
  "token": "YOUR_API_KEY_HERE",
  "expires_at": "2025-12-31T23:59:59Z"
}
```

**Valid Providers:** `gemini`, `linkedin`, `naukri`, `indeed`, `gmail`

**Response:**
```json
{
  "status": "saved"
}
```

---

### 6. Revoke Integration

**Request:**
```http
DELETE /v1/integrations/{provider}
Authorization: Bearer <jwt_token>
```

**Response:**
```json
{
  "status": "revoked"
}
```

---

## Error Responses

```json
{
  "detail": "Error message"
}
```

| Status | Description |
|--------|-------------|
| 401 | Unauthorized - invalid/missing token |
| 404 | Profile not found |
| 422 | Validation error |
| 500 | Internal server error |

---

## Testing

Generate a test token:
```bash
python get_token.py
```

Requires `.env` file with:
- `SUPABASE_URL`
- `SUPABASE_KEY`
- `JWT_SECRET`
