"""Insurance Claims Gateway Creation"""
import boto3
import os
from dotenv import load_dotenv, set_key

load_dotenv()

AWS_REGION = os.getenv('AWS_REGION', 'us-east-1')
COGNITO_USERPOOL_ID = os.getenv('COGNITO_USERPOOL_ID')
COGNITO_CLIENT_ID = os.getenv('COGNITO_CLIENT_ID')
GATEWAY_NAME = os.getenv('GATEWAY_NAME', 'Insurance-Claims-Gateway')
ROLE_ARN = os.getenv('ROLE_ARN')

bedrock_agent_core_client = boto3.client('bedrock-agentcore-control', region_name=AWS_REGION)

auth_config = {
    "customJWTAuthorizer": { 
        "allowedClients": [COGNITO_CLIENT_ID],
        "discoveryUrl": f"https://cognito-idp.{AWS_REGION}.amazonaws.com/{COGNITO_USERPOOL_ID}/.well-known/openid-configuration"
    }
}

try:
    create_response = bedrock_agent_core_client.create_gateway(
        name=GATEWAY_NAME,
        roleArn=ROLE_ARN,
        protocolType='MCP',
        authorizerType='CUSTOM_JWT',
        authorizerConfiguration=auth_config,
        description='Insurance Claims Processing Gateway'
    )

    gateway_id = create_response.get('gatewayId')
    gateway_arn = create_response.get('gatewayArn')
    
    print(f"Gateway ID: {gateway_id}")
    print(f"Gateway ARN: {gateway_arn}")

    if gateway_id:
        set_key('.env', 'GATEWAY_ID', gateway_id)
        set_key('.env', 'GATEWAY_ARN', gateway_arn)

except Exception as e:
    print(f"Error: {e}")