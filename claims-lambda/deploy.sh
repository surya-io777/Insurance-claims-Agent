#!/bin/bash

FUNCTION_NAME="InsuranceClaimsLambda"
ROLE_ARN="arn:aws:iam::ACCOUNT_ID:role/InsuranceClaimsLambdaRole"
REGION="us-east-1"

zip -r function.zip lambda_function.py

aws lambda create-function \
    --function-name $FUNCTION_NAME \
    --runtime python3.11 \
    --role $ROLE_ARN \
    --handler lambda_function.lambda_handler \
    --zip-file fileb://function.zip \
    --timeout 300 \
    --memory-size 512 \
    --region $REGION

echo "Lambda ARN:"
aws lambda get-function --function-name $FUNCTION_NAME --region $REGION --query 'Configuration.FunctionArn' --output text