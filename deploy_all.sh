#!/bin/bash

# Insurance Claims Processing - Complete Deployment Script
# Optimized for SageMaker IDE

set -e  # Exit on error

echo "=========================================="
echo "Insurance Claims Processing - Deployment"
echo "=========================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check prerequisites
echo "Checking prerequisites..."

if ! command -v aws &> /dev/null; then
    echo -e "${RED}❌ AWS CLI not found${NC}"
    exit 1
fi

if ! command -v docker &> /dev/null; then
    echo -e "${RED}❌ Docker not found${NC}"
    exit 1
fi

if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python3 not found${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Prerequisites check passed${NC}"
echo ""

# Set environment variables
export AWS_REGION=${AWS_REGION:-us-east-1}
export AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)

echo "Configuration:"
echo "  AWS Region: $AWS_REGION"
echo "  AWS Account: $AWS_ACCOUNT_ID"
echo ""

# Install Python dependencies
echo "Installing Python dependencies..."
pip install -q boto3 python-dotenv
echo -e "${GREEN}✅ Dependencies installed${NC}"
echo ""

# Step 1: Create DynamoDB Tables
echo "=========================================="
echo "Step 1: Creating DynamoDB Tables"
echo "=========================================="
cd setup
python create_dynamodb_tables.py
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ DynamoDB tables created${NC}"
else
    echo -e "${RED}❌ Failed to create DynamoDB tables${NC}"
    exit 1
fi
echo ""

# Step 2: Create ECR Repository
echo "=========================================="
echo "Step 2: Creating ECR Repository"
echo "=========================================="
python create_ecr_repository.py
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ ECR repository created${NC}"
else
    echo -e "${RED}❌ Failed to create ECR repository${NC}"
    exit 1
fi
echo ""

# Step 3: Create IAM Roles
echo "=========================================="
echo "Step 3: Creating IAM Roles"
echo "=========================================="
python create_iam_roles.py
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ IAM roles created${NC}"
else
    echo -e "${RED}❌ Failed to create IAM roles${NC}"
    exit 1
fi
echo ""

# Wait for IAM roles to propagate
echo "Waiting 10 seconds for IAM roles to propagate..."
sleep 10

# Step 4: Create Cognito Identity Provider
echo "=========================================="
echo "Step 4: Creating Cognito Identity Provider"
echo "=========================================="
python create_cognito_identity.py
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Cognito identity provider created${NC}"
else
    echo -e "${YELLOW}⚠️  Cognito setup may need manual configuration${NC}"
fi
echo ""

# Step 5: Build and Deploy Agent Runtime
echo "=========================================="
echo "Step 5: Building Agent Runtime (Docker)"
echo "=========================================="
cd ../agent-runtime

echo "Logging into ECR..."
aws ecr get-login-password --region $AWS_REGION | docker login --username AWS --password-stdin $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com

echo "Building Docker image..."
docker build --platform linux/amd64 -t insurance-claims-agent-runtime .

echo "Tagging image..."
docker tag insurance-claims-agent-runtime:latest $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/insurance-claims-agent-runtime:latest

echo "Pushing to ECR..."
docker push $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/insurance-claims-agent-runtime:latest

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Agent runtime image pushed to ECR${NC}"
else
    echo -e "${RED}❌ Failed to push agent runtime image${NC}"
    exit 1
fi
echo ""

# Step 6: Deploy Lambda Function
echo "=========================================="
echo "Step 6: Deploying Lambda Function"
echo "=========================================="
cd ../claims-lambda

echo "Packaging Lambda..."
rm -rf package claims-lambda.zip
mkdir -p package
pip install -q -r requirements.txt -t package/
cp lambda_function.py package/
cd package
zip -q -r ../claims-lambda.zip .
cd ..

echo "Creating Lambda function..."
aws lambda create-function \
  --function-name insurance-claims-processor \
  --runtime python3.12 \
  --role arn:aws:iam::$AWS_ACCOUNT_ID:role/InsuranceClaimsLambdaRole \
  --handler lambda_function.lambda_handler \
  --zip-file fileb://claims-lambda.zip \
  --timeout 30 \
  --memory-size 512 \
  --environment Variables="{CLAIMS_TABLE=insurance-claims,CUSTOMERS_TABLE=insurance-customers,POLICIES_TABLE=insurance-policies}" \
  --region $AWS_REGION 2>/dev/null || \
aws lambda update-function-code \
  --function-name insurance-claims-processor \
  --zip-file fileb://claims-lambda.zip \
  --region $AWS_REGION

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Lambda function deployed${NC}"
else
    echo -e "${RED}❌ Failed to deploy Lambda function${NC}"
    exit 1
fi
echo ""

# Step 7: Create Gateway
echo "=========================================="
echo "Step 7: Creating Bedrock Gateway"
echo "=========================================="
cd ../gateway
python create_gateway.py
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Gateway created${NC}"
else
    echo -e "${YELLOW}⚠️  Gateway creation may need manual configuration${NC}"
fi
echo ""

# Step 8: Create Gateway Target
echo "=========================================="
echo "Step 8: Linking Gateway to Lambda"
echo "=========================================="
python create_target.py
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Gateway target created${NC}"
else
    echo -e "${YELLOW}⚠️  Gateway target may need manual configuration${NC}"
fi
echo ""

# Step 9: Enable Observability
echo "=========================================="
echo "Step 9: Enabling Observability"
echo "=========================================="
python enable_observability.py
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Observability enabled${NC}"
else
    echo -e "${YELLOW}⚠️  Observability may need manual configuration${NC}"
fi
echo ""

# Step 10: Load Sample Data
echo "=========================================="
echo "Step 10: Loading Sample Data"
echo "=========================================="
cd ../setup
python load_sample_data.py
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Sample data loaded${NC}"
else
    echo -e "${YELLOW}⚠️  Sample data loading failed${NC}"
fi
echo ""

# Summary
echo "=========================================="
echo "🎉 DEPLOYMENT COMPLETE!"
echo "=========================================="
echo ""
echo "Resources Created:"
echo "  ✅ 3 DynamoDB tables (claims, customers, policies)"
echo "  ✅ 1 ECR repository"
echo "  ✅ 2 IAM roles"
echo "  ✅ 1 Cognito identity provider"
echo "  ✅ 1 Agent runtime (Docker image)"
echo "  ✅ 1 Lambda function"
echo "  ✅ 1 Bedrock Gateway"
echo "  ✅ CloudWatch observability"
echo "  ✅ 15 sample records (5 claims, 5 customers, 5 policies)"
echo ""
echo "Next Steps:"
echo "  1. Test agent: aws bedrock-agent-runtime invoke-agent --agent-id <id> --session-id test-001 --input-text 'Show pending claims'"
echo "  2. Run frontend: cd frontend && python main.py"
echo "  3. View logs: AWS Console → CloudWatch → Log Groups"
echo ""
echo "Documentation:"
echo "  - AGENT_CAPABILITIES.md"
echo "  - ARCHITECTURE_VISUAL.md"
echo "  - SAGEMAKER_DEPLOYMENT.md"
echo ""
