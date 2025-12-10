# Git to SageMaker Deployment Checklist

Complete checklist to deploy from local machine to SageMaker IDE.

---

## **PART 1: LOCAL MACHINE (5 minutes)**

### ☐ Step 1: Verify Files
```bash
cd bedrock-insurance-claims
ls -la
```
**Expected files:**
- agent-runtime/
- claims-lambda/
- frontend/
- gateway/
- setup/
- deploy_all.sh
- README.md
- .gitignore

### ☐ Step 2: Initialize Git
```bash
git init
git add .
git commit -m "Initial commit: Bedrock Insurance Claims"
```

### ☐ Step 3: Create Remote Repository

**Option A: GitHub**
1. Go to https://github.com/new
2. Create repository: `bedrock-insurance-claims`
3. Copy repository URL

**Option B: AWS CodeCommit**
```bash
aws codecommit create-repository --repository-name bedrock-insurance-claims --region us-east-1
```
Copy the cloneUrlHttp from output

### ☐ Step 4: Push to Remote
```bash
git remote add origin <your-repo-url>
git branch -M main
git push -u origin main
```

### ☐ Step 5: Verify Push
- Go to GitHub/CodeCommit
- Verify all files are visible
- Check README.md displays correctly

---

## **PART 2: SAGEMAKER SETUP (10 minutes)**

### ☐ Step 1: Open SageMaker Studio
1. AWS Console → SageMaker
2. Click "Studio" in left menu
3. Click "Open Studio" (wait 2-3 minutes)

### ☐ Step 2: Open Terminal
- File → New → Terminal
- Terminal opens at bottom

### ☐ Step 3: Verify Environment
```bash
# Check Python
python3 --version
# Expected: Python 3.10 or higher

# Check Docker
docker --version
# Expected: Docker version 20.x or higher

# Check AWS CLI
aws --version
# Expected: aws-cli/2.x

# Check region
aws configure get region
# Expected: us-east-1 or your preferred region
```

### ☐ Step 4: Set AWS Region (if needed)
```bash
aws configure set region us-east-1
```

### ☐ Step 5: Verify Bedrock Access
```bash
aws bedrock list-foundation-models --region us-east-1 --query 'modelSummaries[?contains(modelId, `claude`)].modelId' --output text
```
**Expected:** List of Claude models

---

## **PART 3: CLONE AND DEPLOY (15 minutes)**

### ☐ Step 1: Clone Repository
```bash
cd /home/sagemaker-user
git clone <your-repo-url>
cd bedrock-insurance-claims
```

### ☐ Step 2: Verify Files
```bash
ls -la
# Should see all folders and files
```

### ☐ Step 3: Set Environment Variables
```bash
export AWS_REGION=us-east-1
export AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
echo "Region: $AWS_REGION"
echo "Account: $AWS_ACCOUNT_ID"
```

### ☐ Step 4: Make Script Executable
```bash
chmod +x deploy_all.sh
```

### ☐ Step 5: Run Deployment
```bash
./deploy_all.sh
```

**Expected output:**
```
==========================================
Insurance Claims Processing - Deployment
==========================================

✅ Prerequisites check passed
✅ DynamoDB tables created
✅ ECR repository created
✅ IAM roles created
✅ Cognito identity provider created
✅ Agent runtime image pushed to ECR
✅ Lambda function deployed
✅ Gateway created
✅ Gateway target created
✅ Observability enabled
✅ Sample data loaded

🎉 DEPLOYMENT COMPLETE!
```

**Duration:** 10-15 minutes (Docker build takes longest)

---

## **PART 4: VERIFICATION (5 minutes)**

### ☐ Step 1: Check DynamoDB Tables
```bash
aws dynamodb list-tables --region $AWS_REGION
```
**Expected:** insurance-claims, insurance-customers, insurance-policies

### ☐ Step 2: Check Lambda Function
```bash
aws lambda get-function --function-name insurance-claims-processor --region $AWS_REGION
```
**Expected:** Function details with State: Active

### ☐ Step 3: Check ECR Image
```bash
aws ecr describe-images --repository-name insurance-claims-agent-runtime --region $AWS_REGION
```
**Expected:** Image with tag "latest"

### ☐ Step 4: Verify Sample Data
```bash
aws dynamodb scan --table-name insurance-claims --region $AWS_REGION --select COUNT
```
**Expected:** Count: 5

### ☐ Step 5: Test Agent (Manual)
```bash
# Note: You'll need the agent-id from deployment output
aws bedrock-agent-runtime invoke-agent \
  --agent-id <your-agent-id> \
  --session-id test-session-001 \
  --input-text "Show me all pending claims" \
  --region $AWS_REGION
```

---

## **PART 5: RUN FRONTEND (Optional - 5 minutes)**

### ☐ Step 1: Install Dependencies
```bash
cd frontend
pip install -r requirements.txt
```

### ☐ Step 2: Configure Environment
```bash
# Create .env file
cat > .env << EOF
AWS_REGION=$AWS_REGION
AGENT_ID=<your-agent-id-from-deployment>
EOF
```

### ☐ Step 3: Run Frontend
```bash
python main.py
```

### ☐ Step 4: Access Frontend
- SageMaker provides a proxy URL
- Look for: "Running on http://0.0.0.0:8000"
- Access via SageMaker proxy (check Studio documentation)

---

## **TROUBLESHOOTING**

### Issue: Docker build fails
**Solution:**
```bash
# Check Docker daemon
sudo systemctl status docker

# Check disk space
df -h

# Clean Docker cache
docker system prune -a
```

### Issue: IAM role not found
**Solution:**
```bash
# Wait 30 seconds for IAM propagation
sleep 30

# Verify role exists
aws iam get-role --role-name InsuranceClaimsLambdaRole
```

### Issue: Lambda deployment fails
**Solution:**
```bash
# Check if function exists
aws lambda get-function --function-name insurance-claims-processor

# If exists, update instead
aws lambda update-function-code \
  --function-name insurance-claims-processor \
  --zip-file fileb://claims-lambda.zip
```

### Issue: Bedrock access denied
**Solution:**
```bash
# Check Bedrock service availability in region
aws bedrock list-foundation-models --region us-east-1

# Request Bedrock access in AWS Console
# Console → Bedrock → Model access → Request access
```

### Issue: Git clone fails
**Solution:**
```bash
# For GitHub with private repo
git clone https://<token>@github.com/username/repo.git

# For CodeCommit
git config --global credential.helper '!aws codecommit credential-helper $@'
git config --global credential.UseHttpPath true
```

---

## **COST TRACKING**

### During Deployment
- SageMaker Studio: ~$0.05/hour (ml.t3.medium)
- ECR storage: ~$0.10/GB/month
- DynamoDB: Free tier (25GB, 25 WCU, 25 RCU)

### After Deployment (Running)
- Lambda: $0.20/million requests
- Bedrock Agent: ~$0.003/request
- CloudWatch: $0.50/GB logs

**Estimated Total:** $10-50/month (low usage)

---

## **SUCCESS CRITERIA**

✅ All 10 deployment steps completed without errors
✅ 3 DynamoDB tables contain sample data
✅ Lambda function responds to test invocations
✅ Agent runtime image in ECR
✅ CloudWatch logs show agent activity
✅ Frontend loads and connects to agent

---

## **NEXT STEPS AFTER DEPLOYMENT**

1. ☐ Review [AGENT_CAPABILITIES.md](AGENT_CAPABILITIES.md)
2. ☐ Test all agent capabilities with sample queries
3. ☐ Customize agent prompts in `agent-runtime/insurance_agent_runtime.py`
4. ☐ Add custom MCP tools in `claims-lambda/lambda_function.py`
5. ☐ Configure production authentication
6. ☐ Set up CloudWatch alarms
7. ☐ Deploy frontend to ECS/EC2 for production
8. ☐ Integrate with existing insurance systems

---

## **SUPPORT RESOURCES**

- **AWS Bedrock Docs**: https://docs.aws.amazon.com/bedrock/
- **SageMaker Studio**: https://docs.aws.amazon.com/sagemaker/latest/dg/studio.html
- **Strands SDK**: https://github.com/awslabs/strands
- **Project Docs**: See README.md and all *_EXPLAINED.md files

---

## **ESTIMATED TIME**

- Part 1 (Local): 5 minutes
- Part 2 (SageMaker Setup): 10 minutes
- Part 3 (Deploy): 15 minutes
- Part 4 (Verify): 5 minutes
- Part 5 (Frontend): 5 minutes

**Total: 40 minutes** (first time)
**Total: 20 minutes** (subsequent deployments)
