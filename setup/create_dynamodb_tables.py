"""Create DynamoDB Tables"""
import boto3

dynamodb = boto3.client('dynamodb', region_name='us-east-1')

tables = [
    {
        'TableName': 'bedrock-insurance-claims-dev-claims',
        'KeySchema': [{'AttributeName': 'claim_id', 'KeyType': 'HASH'}],
        'AttributeDefinitions': [
            {'AttributeName': 'claim_id', 'AttributeType': 'S'},
            {'AttributeName': 'status', 'AttributeType': 'S'}
        ],
        'GlobalSecondaryIndexes': [{
            'IndexName': 'StatusIndex',
            'KeySchema': [{'AttributeName': 'status', 'KeyType': 'HASH'}],
            'Projection': {'ProjectionType': 'ALL'}
        }],
        'BillingMode': 'PAY_PER_REQUEST'
    },
    {
        'TableName': 'bedrock-insurance-claims-dev-customers',
        'KeySchema': [{'AttributeName': 'customer_id', 'KeyType': 'HASH'}],
        'AttributeDefinitions': [{'AttributeName': 'customer_id', 'AttributeType': 'S'}],
        'BillingMode': 'PAY_PER_REQUEST'
    },
    {
        'TableName': 'bedrock-insurance-claims-dev-policies',
        'KeySchema': [{'AttributeName': 'policy_number', 'KeyType': 'HASH'}],
        'AttributeDefinitions': [{'AttributeName': 'policy_number', 'AttributeType': 'S'}],
        'BillingMode': 'PAY_PER_REQUEST'
    }
]

for table in tables:
    try:
        dynamodb.create_table(**table)
        print(f"Created: {table['TableName']}")
    except dynamodb.exceptions.ResourceInUseException:
        print(f"Already exists: {table['TableName']}")
    except Exception as e:
        print(f"Error creating {table['TableName']}: {e}")