# Quick Start - 15 Minutes to Deployment

Fast track deployment guide for experienced AWS users.

---

## **Prerequisites**
- AWS Account with Bedrock access
- SageMaker Studio running
- Git repository created

---

## **Step 1: Push to Git (Local Machine)**
```bash
cd bedrock-insurance-claims
git init
git add .
git commit -m "Initial commit"
git remote add origin <your-repo-url>
git push -u origin main
```

---

## **Step 2: Clone in SageMaker (SageMaker Terminal)**
```bash
cd /home/sagemaker-user
git clone <your-repo-url>
cd bedrock-insurance-claims
export AWS_REGION=us-east-1
export AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
```

---

## **Step 3: Run Deployment Script**
```bash
chmod +x deploy_all.sh
./deploy_all.sh
```

This script will:
1. ✅ Create 3 DynamoDB tables
2. ✅ Create ECR repository
3. ✅ Create 2 IAM roles
4. ✅ Create Cognito identity provider
5. ✅ Build & push Docker image
6. ✅ Deploy agent to Bedrock AgentCore
7. ✅ Deploy Lambda function
8. ✅ Create & configure Gateway
9. ✅ Enable observability

---

## **Step 4: Load Sample Data**
```bash
cd setup
python load_sample_data.py
```

---

## **Step 5: Test Agent**
```bash
aws bedrock-agent-runtime invoke-agent \
  --agent-id $(cat ../agent-runtime/.agent_id) \
  --session-id test-001 \
  --input-text "Show me all pending claims" \
  --region $AWS_REGION
```

---

## **Step 6: Run Frontend (Optional)**
```bash
cd ../frontend
pip install -r requirements.txt
python main.py
```

---

## **Done! 🎉**

Your insurance claims processing system is now live.

**Test Queries:**
- "Show me all pending claims"
- "Analyze fraud risk for claim CLM-2024-003"
- "What's the status of claim CLM-2024-001?"
- "Show me claims with high fraud risk"

**Access:**
- Frontend: http://localhost:8000
- CloudWatch Logs: AWS Console → CloudWatch → Log Groups
- DynamoDB: AWS Console → DynamoDB → Tables

**Next Steps:**
- Review [AGENT_CAPABILITIES.md](AGENT_CAPABILITIES.md)
- Customize agent prompts in `agent-runtime/insurance_agent_runtime.py`
- Add more tools in `claims-lambda/lambda_function.py`
- Deploy frontend to production (ECS/EC2)
