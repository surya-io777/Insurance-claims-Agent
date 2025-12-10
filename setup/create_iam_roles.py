"""Create IAM Roles"""
import boto3
import json

iam = boto3.client('iam')

# Lambda Role
lambda_trust = {
    "Version": "2012-10-17",
    "Statement": [{
        "Effect": "Allow",
        "Principal": {"Service": "lambda.amazonaws.com"},
        "Action": "sts:AssumeRole"
    }]
}

lambda_policy = {
    "Version": "2012-10-17",
    "Statement": [{
        "Effect": "Allow",
        "Action": [
            "dynamodb:GetItem",
            "dynamodb:PutItem",
            "dynamodb:UpdateItem",
            "dynamodb:Query",
            "dynamodb:Scan"
        ],
        "Resource": "arn:aws:dynamodb:us-east-1:*:table/bedrock-insurance-claims-dev-*"
    }]
}

try:
    iam.create_role(
        RoleName='InsuranceClaimsLambdaRole',
        AssumeRolePolicyDocument=json.dumps(lambda_trust)
    )
    iam.attach_role_policy(
        RoleName='InsuranceClaimsLambdaRole',
        PolicyArn='arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole'
    )
    iam.put_role_policy(
        RoleName='InsuranceClaimsLambdaRole',
        PolicyName='DynamoDBAccess',
        PolicyDocument=json.dumps(lambda_policy)
    )
    print("Created: InsuranceClaimsLambdaRole")
except iam.exceptions.EntityAlreadyExistsException:
    print("Lambda role already exists")

# Agent Role
agent_trust = {
    "Version": "2012-10-17",
    "Statement": [{
        "Effect": "Allow",
        "Principal": {"Service": "bedrock-agentcore.amazonaws.com"},
        "Action": "sts:AssumeRole"
    }]
}

agent_policy = {
    "Version": "2012-10-17",
    "Statement": [{
        "Effect": "Allow",
        "Action": ["bedrock:InvokeModel", "bedrock-agentcore:*"],
        "Resource": "*"
    }]
}

try:
    iam.create_role(
        RoleName='InsuranceClaimsAgentRole',
        AssumeRolePolicyDocument=json.dumps(agent_trust)
    )
    iam.put_role_policy(
        RoleName='InsuranceClaimsAgentRole',
        PolicyName='BedrockAccess',
        PolicyDocument=json.dumps(agent_policy)
    )
    print("Created: InsuranceClaimsAgentRole")
except iam.exceptions.EntityAlreadyExistsException:
    print("Agent role already exists")