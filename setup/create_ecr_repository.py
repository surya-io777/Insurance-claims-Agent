"""Create ECR Repository"""
import boto3

ecr = boto3.client('ecr', region_name='us-east-1')

try:
    response = ecr.create_repository(
        repositoryName='bedrock-insurance-claims-agent-runtime',
        imageScanningConfiguration={'scanOnPush': True},
        encryptionConfiguration={'encryptionType': 'AES256'}
    )
    print(f"ECR Repository: {response['repository']['repositoryUri']}")
except ecr.exceptions.RepositoryAlreadyExistsException:
    print("ECR Repository already exists")
except Exception as e:
    print(f"Error: {e}")