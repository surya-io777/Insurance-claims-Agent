"""Create Gateway Target for Lambda"""
import boto3
import os
from dotenv import load_dotenv

load_dotenv()

AWS_REGION = os.getenv('AWS_REGION', 'us-east-1')
GATEWAY_ID = os.getenv('GATEWAY_ID')
LAMBDA_ARN = os.getenv('LAMBDA_ARN')

client = boto3.client('bedrock-agentcore-control', region_name=AWS_REGION)

try:
    response = client.create_gateway_target(
        gatewayIdentifier=GATEWAY_ID,
        targetName='insurance-claims-target',
        targetType='LAMBDA',
        lambdaConfiguration={'lambdaArn': LAMBDA_ARN}
    )
    
    print(f"Target created: {response['targetId']}")
    
except Exception as e:
    print(f"Error: {e}")