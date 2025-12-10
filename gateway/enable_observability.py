"""Enable Observability for Gateway"""
import boto3
import os
from dotenv import load_dotenv

load_dotenv()

gateway_id = os.getenv('GATEWAY_ID')
gateway_arn = os.getenv('GATEWAY_ARN')
region = os.getenv('AWS_REGION', 'us-east-1')

sts = boto3.client('sts', region_name=region)
account_id = sts.get_caller_identity()['Account']

logs = boto3.client('logs', region_name=region)

log_group_name = f'/aws/vendedlogs/bedrock-agentcore/{gateway_id}'

try:
    logs.create_log_group(logGroupName=log_group_name)
    print(f"Created log group: {log_group_name}")
except logs.exceptions.ResourceAlreadyExistsException:
    print(f"Log group exists: {log_group_name}")

log_group_arn = f'arn:aws:logs:{region}:{account_id}:log-group:{log_group_name}'

try:
    logs.put_delivery_destination(
        name=f"{gateway_id}-logs-destination",
        deliveryDestinationType='CWL',
        deliveryDestinationConfiguration={
            'destinationResourceArn': log_group_arn
        }
    )
    print(f"Observability enabled for {gateway_id}")
except Exception as e:
    print(f"Error: {e}")