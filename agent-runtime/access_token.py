"""Cognito Access Token Management"""
import os
import requests
from dotenv import load_dotenv
try:
    from bedrock_agentcore.identity.auth import requires_access_token
except ImportError:
    print("Warning: bedrock_agentcore not installed, using direct Cognito only")
    requires_access_token = None

load_dotenv()

def get_cognito_token_direct():
    """Get token directly from Cognito"""
    try:
        cognito_domain = os.getenv("COGNITO_DOMAIN")
        client_id = os.getenv("COGNITO_CLIENT_ID")
        client_secret = os.getenv("COGNITO_CLIENT_SECRET")
        
        if not all([cognito_domain, client_id, client_secret]):
            raise ValueError("Missing Cognito configuration")
        
        token_url = f"{cognito_domain}/oauth2/token"
        
        response = requests.post(
            token_url,
            headers={'Content-Type': 'application/x-www-form-urlencoded'},
            data={
                'grant_type': 'client_credentials',
                'client_id': client_id,
                'client_secret': client_secret,
                'scope': 'insurance-claims-oauth/invoke'
            },
            timeout=30
        )
        response.raise_for_status()
        
        return response.json().get('access_token')
        
    except Exception as e:
        print(f"Error getting Cognito token: {e}")
        return None

@requires_access_token(
    provider_name="insurance-claims-identity-provider",
    scopes=[],
    auth_flow="M2M"
)
def get_gateway_access_token_bedrock(access_token: str):
    """Get token using Bedrock AgentCore workload identity"""
    return access_token

def get_gateway_access_token():
    """Get access token with fallback"""
    try:
        return get_gateway_access_token_bedrock()
    except ValueError as e:
        if "Workload access token has not been set" in str(e):
            token = get_cognito_token_direct()
            if token:
                return token
            raise Exception("Failed to obtain token")
        raise e
    except Exception:
        token = get_cognito_token_direct()
        if token:
            return token
        raise Exception("Failed to obtain token")