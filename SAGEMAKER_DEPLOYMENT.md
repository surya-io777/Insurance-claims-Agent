# SageMaker IDE Deployment Guide

Complete step-by-step guide to deploy the Insurance Claims system using SageMaker IDE.

---

## **PHASE 1: Local Machine - Push to Git**

### Step 1: Initialize Git Repository
```bash
cd bedrock-insurance-claims
git init
git add .
git commit -m "Initial commit: Bedrock Insurance Claims system"
```

### Step 2: Push to GitHub/CodeCommit
**Option A: GitHub**
```bash
git remote add origin https://github.com/YOUR_USERNAME/bedrock-insurance-claims.git
git branch -M main
git push -u origin main
```

**Option B: AWS CodeCommit**
```bash
aws codecommit create-repository --repository-name bedrock-insurance-claims
git remote add origin https://git-codecommit.us-east-1.amazonaws.com/v1/repos/bedrock-insurance-claims
git push -u origin main
```

---

## **PHASE 2: SageMaker IDE - Clone and Setup**

### Step 1: Open SageMaker Studio
1. Go to AWS Console → SageMaker → Studio
2. Create domain (if not exists) → Open Studio
3. Wait for JupyterLab environment to load

### Step 2: Open Terminal in SageMaker
- Click **File** → **New** → **Terminal**

### Step 3: Clone Repository
```bash
cd /home/sagemaker-user
git clone <your-repo-url>
cd bedrock-insurance-claims
```

### Step 4: Verify Docker is Available
```bash
docker --version
# Should show: Docker version 20.x or higher
```

### Step 5: Configure AWS Credentials
```bash
# Set region
export AWS_REGION=us-east-1

# Get account ID
export AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
echo "Account ID: $AWS_ACCOUNT_ID"

# Verify Bedrock access
aws bedrock list-foundation-models --region us-east-1 --query 'modelSummaries[?contains(modelId, `claude-3-sonnet`)].modelId' --output text
```

---

## **PHASE 3: Deploy Infrastructure**

### Step 1: Install Python Dependencies
```bash
pip install boto3 python-dotenv
```

### Step 2: Create DynamoDB Tables
```bash
cd setup
python create_dynamodb_tables.py
# Expected: 3 tables created (claims, customers, policies)
```

### Step 3: Create ECR Repository
```bash
python create_ecr_repository.py
# Expected: ECR repository created
```

### Step 4: Create IAM Roles
```bash
python create_iam_roles.py
# Expected: 2 roles created (Lambda, Agent)
```

### Step 5: Create Cognito Identity Provider
```bash
python create_cognito_identity.py
# Expected: OAuth2 credential provider created
# SAVE THE OUTPUT: provider_id, client_id, client_secret
```

---

## **PHASE 4: Deploy Agent Runtime (Docker Build)**

### Step 1: Build and Push Agent Runtime
```bash
cd ../agent-runtime

# Login to ECR
aws ecr get-login-password --region $AWS_REGION | docker login --username AWS --password-stdin $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com

# Build image
docker build --platform linux/amd64 -t insurance-claims-agent-runtime .

# Tag image
docker tag insurance-claims-agent-runtime:latest $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/insurance-claims-agent-runtime:latest

# Push to ECR
docker push $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/insurance-claims-agent-runtime:latest
```

### Step 2: Deploy Agent to Bedrock AgentCore
```bash
# Install Bedrock AgentCore CLI (if not available)
pip install bedrock-agentcore-cli

# Deploy agent
bedrock-agentcore deploy \
  --config .bedrock_agentcore.yaml \
  --image $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/insurance-claims-agent-runtime:latest \
  --region $AWS_REGION

# SAVE THE OUTPUT: agent_id
```

---

## **PHASE 5: Deploy Lambda Function**

### Step 1: Package Lambda
```bash
cd ../claims-lambda
mkdir -p package
pip install -r requirements.txt -t package/
cp lambda_function.py package/
cd package
zip -r ../claims-lambda.zip .
cd ..
```

### Step 2: Create Lambda Function
```bash
aws lambda create-function \
  --function-name insurance-claims-processor \
  --runtime python3.12 \
  --role arn:aws:iam::$AWS_ACCOUNT_ID:role/InsuranceClaimsLambdaRole \
  --handler lambda_function.lambda_handler \
  --zip-file fileb://claims-lambda.zip \
  --timeout 30 \
  --memory-size 512 \
  --environment Variables="{CLAIMS_TABLE=insurance-claims,CUSTOMERS_TABLE=insurance-customers,POLICIES_TABLE=insurance-policies}" \
  --region $AWS_REGION

# SAVE THE OUTPUT: function_arn
```

---

## **PHASE 6: Configure Gateway**

### Step 1: Create Gateway
```bash
cd ../gateway
python create_gateway.py
# SAVE THE OUTPUT: gateway_id
```

### Step 2: Create Target (Link Lambda)
```bash
# Edit create_target.py and add your lambda_arn and gateway_id
python create_target.py
# SAVE THE OUTPUT: target_id
```

### Step 3: Enable Observability
```bash
python enable_observability.py
```

---

## **PHASE 7: Load Sample Data**

```bash
cd ../setup
python load_sample_data.py
# Expected: 5 claims, 5 customers, 5 policies loaded
```

---

## **PHASE 8: Test Agent**

### Test via AWS CLI
```bash
aws bedrock-agent-runtime invoke-agent \
  --agent-id <your-agent-id> \
  --session-id test-session-001 \
  --input-text "Show me all pending claims" \
  --region $AWS_REGION
```

---

## **PHASE 9: Deploy Frontend (Optional)**

### Option A: Run in SageMaker (Testing)
```bash
cd ../frontend
pip install -r requirements.txt
python main.py
# Access via SageMaker proxy URL
```

### Option B: Deploy to EC2/ECS (Production)
- Use frontend/Dockerfile
- Deploy to ECS Fargate or EC2
- Configure ALB with HTTPS

---

## **VERIFICATION CHECKLIST**

- [ ] DynamoDB tables created (3 tables)
- [ ] ECR repository created
- [ ] IAM roles created (2 roles)
- [ ] Cognito identity provider created
- [ ] Agent runtime deployed to Bedrock AgentCore
- [ ] Lambda function deployed
- [ ] Gateway created and linked
- [ ] Observability enabled
- [ ] Sample data loaded (15 records)
- [ ] Agent responds to test queries

---

## **TROUBLESHOOTING**

### Docker Build Fails
```bash
# Check Docker daemon
sudo systemctl status docker

# Check disk space
df -h
```

### Lambda Deployment Fails
```bash
# Verify IAM role exists
aws iam get-role --role-name InsuranceClaimsLambdaRole

# Check Lambda logs
aws logs tail /aws/lambda/insurance-claims-processor --follow
```

### Agent Not Responding
```bash
# Check agent status
aws bedrock-agent get-agent --agent-id <your-agent-id>

# Check CloudWatch logs
aws logs tail /aws/bedrock/agents/<agent-id> --follow
```

### DynamoDB Access Denied
```bash
# Verify IAM permissions
aws dynamodb list-tables
```

---

## **COST ESTIMATE**

- **DynamoDB**: $0 (free tier: 25GB storage, 25 WCU, 25 RCU)
- **Lambda**: $0.20/million requests + $0.0000166667/GB-second
- **Bedrock AgentCore**: Pay per invocation (~$0.003/request)
- **SageMaker Studio**: ~$0.05/hour (ml.t3.medium)
- **ECR**: $0.10/GB/month storage
- **CloudWatch**: $0.50/GB ingested

**Estimated Monthly Cost**: $10-50 (low usage)

---

## **NEXT STEPS**

1. ✅ Deploy infrastructure
2. ✅ Test with sample data
3. 🔄 Customize agent prompts
4. 🔄 Add more MCP tools
5. 🔄 Integrate with production systems
6. 🔄 Set up CI/CD pipeline
7. 🔄 Configure monitoring alerts
8. 🔄 Deploy frontend to production

---

## **SUPPORT**

- AWS Bedrock Documentation: https://docs.aws.amazon.com/bedrock/
- Strands SDK: https://github.com/awslabs/strands
- Issues: Create GitHub issue in repository
