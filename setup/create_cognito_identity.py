"""Create Cognito Identity Provider for Bedrock AgentCore"""
import boto3
import os
from dotenv import load_dotenv, set_key

load_dotenv()

region = os.getenv('AWS_REGION', 'us-east-1')
client_id = os.getenv('COGNITO_CLIENT_ID')
client_secret = os.getenv('COGNITO_CLIENT_SECRET')
cognito_domain = os.getenv('COGNITO_DOMAIN')
userpool_id = os.getenv('COGNITO_USERPOOL_ID')

if not all([client_id, client_secret, cognito_domain, userpool_id]):
    print("Error: Missing Cognito configuration in .env")
    exit(1)

bedrock_client = boto3.client('bedrock-agentcore-control', region_name=region)

issuer = f"https://cognito-idp.{region}.amazonaws.com/{userpool_id}"
auth_url = f"{cognito_domain}/oauth2/authorize"
token_url = f"{cognito_domain}/oauth2/token"

try:
    response = bedrock_client.create_oauth2_credential_provider(
        name='insurance-claims-identity-provider',
        credentialProviderVendor='CustomOauth2',
        oauth2ProviderConfigInput={
            'customOauth2ProviderConfig': {
                'clientId': client_id,
                'clientSecret': client_secret,
                'oauthDiscovery': {
                    'authorizationServerMetadata': {
                        'issuer': issuer,
                        'authorizationEndpoint': auth_url,
                        'tokenEndpoint': token_url,
                        'responseTypes': ['code', 'token']
                    }
                }
            }
        }
    )
    
    provider_arn = response['credentialProviderArn']
    print(f"Created identity provider: {provider_arn}")
    
    set_key('.env', 'COGNITO_PROVIDER_NAME', 'insurance-claims-identity-provider')
    set_key('.env', 'COGNITO_PROVIDER_ARN', provider_arn)
    
except Exception as e:
    print(f"Error: {e}")