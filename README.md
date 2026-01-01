# Integrations Stack

OAuth and user tokens management microservice for the AI Career Automation Platform.

## Overview

This stack handles:
- **GitHub OAuth** - Connect user's GitHub account for repo sync
- **Token Storage** - Securely store encrypted API tokens (Gemini, LinkedIn, etc.)
- **Integration Management** - List, connect, and revoke integrations

## Tech Stack

- **Runtime**: Python 3.11
- **Framework**: FastAPI
- **Database**: Supabase (Postgres)
- **Deployment**: AWS Lambda + API Gateway (SAM)
- **Encryption**: Fernet (cryptography library)

## Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| GET | `/v1/integrations` | List all user integrations |
| POST | `/v1/integrations/github/connect` | Start GitHub OAuth flow |
| GET | `/v1/integrations/github/callback` | Handle OAuth callback |
| POST | `/v1/integrations/tokens` | Save user-provided token |
| DELETE | `/v1/integrations/{provider}` | Revoke integration |

## Supported Providers

- `github` - GitHub OAuth
- `gemini` - Google Gemini API key
- `linkedin` - LinkedIn token
- `naukri` - Naukri token
- `indeed` - Indeed token
- `gmail` - Gmail OAuth

## Project Structure

```
integrations-stack/
├── app/
│   ├── main.py              # FastAPI app + Lambda handler
│   ├── config.py            # Environment config
│   ├── dependencies.py      # Auth middleware
│   ├── routers/
│   │   ├── integrations.py  # List/Revoke endpoints
│   │   ├── github.py        # GitHub OAuth endpoints
│   │   └── tokens.py        # Token save endpoint
│   ├── services/
│   │   ├── crypto.py        # Token encryption
│   │   └── github_oauth.py  # GitHub OAuth logic
│   └── models/
│       └── schemas.py       # Pydantic models
├── template.yaml            # AWS SAM template
├── samconfig.toml           # SAM deployment config (DO NOT COMMIT)
├── requirements.txt         # Python dependencies
└── .env                     # Environment variables (DO NOT COMMIT)
```

## Local Development

### Prerequisites
- Python 3.11+
- AWS SAM CLI
- Supabase project

### Setup

```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy and configure environment
cp .env.example .env
# Edit .env with your credentials

# Run locally
uvicorn app.main:app --reload --port 8000
```

### Testing

```bash
# Generate test token
python get_token.py

# Test endpoints
curl http://localhost:8000/health
```

## Deployment

### Build and Deploy

```bash
# Build
sam build

# Deploy
sam deploy
```

### Environment Variables

| Variable | Description |
|----------|-------------|
| `SUPABASE_URL` | Supabase project URL |
| `SUPABASE_KEY` | Supabase service role key |
| `JWT_SECRET` | JWT signing secret |
| `GITHUB_CLIENT_ID` | GitHub OAuth App client ID |
| `GITHUB_CLIENT_SECRET` | GitHub OAuth App client secret |
| `GITHUB_REDIRECT_URI` | OAuth callback URL |
| `ENCRYPTION_KEY` | Fernet key for token encryption |
| `FRONTEND_URL` | Frontend URL for redirects |

## Production URL

```
https://1zhm9ko7t2.execute-api.ap-south-1.amazonaws.com/Prod/
```

## Security Notes

- All tokens are encrypted with Fernet before storage
- JWT authentication required for all endpoints
- Secrets stored in samconfig.toml (gitignored)
- DEV_MODE disabled in production

## Related Stacks

- **GitHub Projects Stack** - Uses GitHub token from this stack
- **Resume Stack** - Uses Gemini token from this stack
- **Job Automation Stack** - Uses portal tokens from this stack
# Integration-stack-CareerAutoMate
