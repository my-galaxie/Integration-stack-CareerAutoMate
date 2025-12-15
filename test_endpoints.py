"""
=============================================================================
INTEGRATIONS STACK - COMPREHENSIVE API TEST SUITE
=============================================================================

SETUP:
  Set these environment variables before running:
  - TEST_PROD_URL: Production API URL
  - TEST_JWT_TOKEN: Valid JWT token for authentication

  Or create a .env file with these values.

USAGE:
  python test_endpoints.py --local    # Test local server
  python test_endpoints.py --prod     # Test production

=============================================================================
"""

import httpx
import json
import sys
import os
import time
from datetime import datetime
from typing import Optional, Dict, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# =============================================================================
# CONFIGURATION
# =============================================================================

# API Base URLs
LOCAL_BASE_URL = os.getenv("TEST_LOCAL_URL", "http://localhost:8000")
PROD_BASE_URL = os.getenv("TEST_PROD_URL", "")

# Test JWT Token - MUST be set via environment variable
TEST_TOKEN = os.getenv("TEST_JWT_TOKEN", "")

# Test data (non-sensitive, can be in code)
TEST_PROVIDER_TOKEN = "test_token_for_testing_only"

# =============================================================================
# TEST UTILITIES
# =============================================================================

class TestResult:
    """Represents the result of a single test case."""
    def __init__(self, name: str, passed: bool, message: str, 
                 duration: float = 0, response: Optional[Dict] = None):
        self.name = name
        self.passed = passed
        self.message = message
        self.duration = duration
        self.response = response
    
    def __str__(self):
        status = "✅ PASS" if self.passed else "❌ FAIL"
        return f"{status} | {self.name} ({self.duration:.0f}ms)\n       {self.message}"


class APIClient:
    """HTTP client wrapper for testing API endpoints."""
    
    def __init__(self, base_url: str, token: str):
        self.base_url = base_url.rstrip("/")
        self.token = token
        self.client = httpx.Client(timeout=30.0)
    
    def _headers(self, authenticated: bool = True) -> Dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if authenticated:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers
    
    def get(self, path: str, authenticated: bool = True) -> tuple:
        start = time.time()
        response = self.client.get(
            f"{self.base_url}{path}",
            headers=self._headers(authenticated)
        )
        duration = (time.time() - start) * 1000
        try:
            data = response.json()
        except:
            data = {"raw": response.text}
        return response.status_code, data, duration
    
    def post(self, path: str, json_data: Optional[Dict] = None, 
             authenticated: bool = True) -> tuple:
        start = time.time()
        response = self.client.post(
            f"{self.base_url}{path}",
            headers=self._headers(authenticated),
            json=json_data
        )
        duration = (time.time() - start) * 1000
        try:
            data = response.json()
        except:
            data = {"raw": response.text}
        return response.status_code, data, duration
    
    def delete(self, path: str, authenticated: bool = True) -> tuple:
        start = time.time()
        response = self.client.delete(
            f"{self.base_url}{path}",
            headers=self._headers(authenticated)
        )
        duration = (time.time() - start) * 1000
        try:
            data = response.json()
        except:
            data = {"raw": response.text}
        return response.status_code, data, duration
    
    def close(self):
        self.client.close()


# =============================================================================
# TEST CASES
# =============================================================================

def test_health_check(client: APIClient) -> TestResult:
    """TEST: Health Check Endpoint - Verify API is running."""
    status, data, duration = client.get("/health", authenticated=False)
    
    if status == 200 and data.get("status") == "healthy":
        return TestResult("Health Check", True, "API is healthy", duration, data)
    else:
        return TestResult("Health Check", False, f"Got: {status} - {data}", duration, data)


def test_health_check_root(client: APIClient) -> TestResult:
    """TEST: Root Endpoint - Verify root returns health status."""
    status, data, duration = client.get("/", authenticated=False)
    
    if status == 200 and data.get("status") == "healthy":
        return TestResult("Root Health Check", True, f"Service: {data.get('service')}", duration, data)
    else:
        return TestResult("Root Health Check", False, f"Got: {status} - {data}", duration, data)


def test_list_integrations(client: APIClient) -> TestResult:
    """TEST: List Integrations - Get all connected integrations."""
    status, data, duration = client.get("/v1/integrations")
    
    if status == 200 and "integrations" in data:
        count = len(data["integrations"])
        return TestResult("List Integrations", True, f"Found {count} integration(s)", duration, data)
    elif status == 401:
        return TestResult("List Integrations", False, "Auth failed - check token", duration, data)
    else:
        return TestResult("List Integrations", False, f"Got: {status} - {data}", duration, data)


def test_list_integrations_no_auth(client: APIClient) -> TestResult:
    """TEST: List Integrations Without Auth - Should reject."""
    status, data, duration = client.get("/v1/integrations", authenticated=False)
    
    if status in [401, 403]:
        return TestResult("List (No Auth)", True, f"Correctly rejected: {status}", duration, data)
    else:
        return TestResult("List (No Auth)", False, f"Should reject, got: {status}", duration, data)


def test_github_connect(client: APIClient) -> TestResult:
    """TEST: GitHub Connect - Start OAuth flow."""
    status, data, duration = client.post("/v1/integrations/github/connect")
    
    if status == 200 and "auth_url" in data:
        auth_url = data["auth_url"]
        is_valid = "github.com" in auth_url and "state=" in auth_url
        if is_valid:
            return TestResult("GitHub Connect", True, "Got valid auth_url", duration)
        else:
            return TestResult("GitHub Connect", False, "Invalid URL format", duration, data)
    else:
        return TestResult("GitHub Connect", False, f"Got: {status} - {data}", duration, data)


def test_github_callback_invalid_state(client: APIClient) -> TestResult:
    """TEST: GitHub Callback - Should reject invalid state."""
    status, data, duration = client.get(
        "/v1/integrations/github/callback?code=fake&state=invalid",
        authenticated=False
    )
    
    if status == 400:
        return TestResult("Callback (Invalid State)", True, "Correctly rejected", duration, data)
    else:
        return TestResult("Callback (Invalid State)", False, f"Got: {status}", duration, data)


def test_save_token(client: APIClient) -> TestResult:
    """TEST: Save Token - Save a provider token."""
    status, data, duration = client.post("/v1/integrations/tokens", {
        "provider": "gemini",
        "token": TEST_PROVIDER_TOKEN
    })
    
    if status == 200 and data.get("status") == "saved":
        return TestResult("Save Token", True, "Token saved", duration, data)
    else:
        return TestResult("Save Token", False, f"Got: {status} - {data}", duration, data)


def test_save_token_invalid_provider(client: APIClient) -> TestResult:
    """TEST: Save Token - Should reject invalid provider."""
    status, data, duration = client.post("/v1/integrations/tokens", {
        "provider": "invalid_xyz",
        "token": "test"
    })
    
    if status == 422:
        return TestResult("Save (Invalid Provider)", True, "Correctly rejected", duration, data)
    else:
        return TestResult("Save (Invalid Provider)", False, f"Got: {status}", duration, data)


def test_revoke_integration(client: APIClient) -> TestResult:
    """TEST: Revoke Integration - Disconnect a provider."""
    # First save a token to revoke
    client.post("/v1/integrations/tokens", {"provider": "linkedin", "token": "temp"})
    
    status, data, duration = client.delete("/v1/integrations/linkedin")
    
    if status == 200 and data.get("status") == "revoked":
        return TestResult("Revoke Integration", True, "Revoked successfully", duration, data)
    else:
        return TestResult("Revoke Integration", False, f"Got: {status} - {data}", duration, data)


def test_revoke_invalid_provider(client: APIClient) -> TestResult:
    """TEST: Revoke - Should reject invalid provider."""
    status, data, duration = client.delete("/v1/integrations/invalid_xyz")
    
    if status == 422:
        return TestResult("Revoke (Invalid Provider)", True, "Correctly rejected", duration, data)
    else:
        return TestResult("Revoke (Invalid Provider)", False, f"Got: {status}", duration, data)


# =============================================================================
# TEST RUNNER
# =============================================================================

def run_all_tests(base_url: str, token: str) -> list:
    """Run all test cases."""
    print(f"\n{'='*60}")
    print("INTEGRATIONS STACK - API TEST SUITE")
    print(f"{'='*60}")
    print(f"Target: {base_url}")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}\n")
    
    if not token:
        print("❌ ERROR: TEST_JWT_TOKEN environment variable not set!")
        print("   Set it in .env file or as environment variable")
        return []
    
    client = APIClient(base_url, token)
    
    tests = [
        test_health_check,
        test_health_check_root,
        test_list_integrations,
        test_list_integrations_no_auth,
        test_github_connect,
        test_github_callback_invalid_state,
        test_save_token,
        test_save_token_invalid_provider,
        test_revoke_integration,
        test_revoke_invalid_provider,
    ]
    
    results = []
    passed = 0
    failed = 0
    
    for test_func in tests:
        try:
            result = test_func(client)
            results.append(result)
            print(result)
            print()
            passed += 1 if result.passed else 0
            failed += 0 if result.passed else 1
        except Exception as e:
            result = TestResult(test_func.__name__, False, f"Exception: {e}", 0)
            results.append(result)
            print(result)
            print()
            failed += 1
    
    client.close()
    
    print(f"{'='*60}")
    print(f"SUMMARY: {passed} passed, {failed} failed, {len(tests)} total")
    print(f"{'='*60}\n")
    
    return results


def main():
    """Main entry point."""
    use_prod = "--prod" in sys.argv
    
    if use_prod:
        if not PROD_BASE_URL:
            print("❌ TEST_PROD_URL not set in environment!")
            sys.exit(1)
        base_url = PROD_BASE_URL
        print("🌐 Testing PRODUCTION")
    else:
        base_url = LOCAL_BASE_URL
        print("💻 Testing LOCAL")
    
    results = run_all_tests(base_url, TEST_TOKEN)
    failed = sum(1 for r in results if not r.passed)
    sys.exit(1 if failed > 0 else 0)


if __name__ == "__main__":
    main()
