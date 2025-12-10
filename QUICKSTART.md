# Insurance Claims System - Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Prerequisites
- Python 3.12+
- AWS Account with credentials configured
- Docker (for agent runtime)

---

## Option 1: Run Frontend Only (Demo Mode)

If you just want to see the UI without deploying the full backend:

### Windows
```cmd
cd frontend
run.bat
```

### Linux/Mac
```bash
cd frontend
chmod +x run.sh
./run.sh
```

### Access
Open browser: `http://localhost:8000`

**Note**: This will show the UI but won't connect to a real agent (you need to deploy the backend first).

---

## Option 2: Full System Deployment

### Step 1: Configure Environment (2 minutes)
```bash
cd bedrock-insurance-claims
cp .env.example .env
```

Edit `.env` with your AWS details:
```bash
AWS_REGION=us-west-2
AWS_ACCOUNT_ID=123456789012
COGNITO_USERPOOL_ID=us-west-2_XXXXXXXXX
COGNITO_APP_CLIENT_ID=your-client-id
COGNITO_CLIENT_SECRET=your-client-secret
COGNITO_DOMAIN=your-domain.auth.us-west-2.amazoncognito.com
```

### Step 2: Deploy Everything (10 minutes)
```bash
chmod +x deploy_all.sh
./deploy_all.sh
```

This will:
1. ✅ Create DynamoDB tables (claims, customers, policies)
2. ✅ Create ECR repository
3. ✅ Create IAM roles
4. ✅ Create Cognito identity provider
5. ✅ Deploy Lambda function
6. ✅ Create Gateway
7. ✅ Enable observability

### Step 3: Deploy Agent Runtime (5 minutes)
```bash
cd agent-runtime
# Update .bedrock_agentcore.yaml with your account ID
docker build -t insurance-claims-agent .
# Push to ECR
aws ecr get-login-password --region us-west-2 | docker login --username AWS --password-stdin YOUR_ACCOUNT.dkr.ecr.us-west-2.amazonaws.com
docker tag insurance-claims-agent:latest YOUR_ACCOUNT.dkr.ecr.us-west-2.amazonaws.com/insurance-claims-agent:latest
docker push YOUR_ACCOUNT.dkr.ecr.us-west-2.amazonaws.com/insurance-claims-agent:latest
# Deploy via Bedrock AgentCore CLI
```

### Step 4: Run Frontend (1 minute)
```bash
cd ../frontend
cp .env.example .env
# Edit .env with AGENT_ARN from step 3
python main.py
```

### Step 5: Access Application
Open browser: `http://localhost:8000`

---

## 🎯 First Time Usage

### 1. Login
- **Agent ID**: `agent001` (or any text)
- **Password**: `password123` (or any text)
- Click **Sign In**

### 2. Try These Queries

**Check Fraud Risk**:
```
Analyze fraud risk for a claim with amount $75,000 and description "car accident on highway"
```

**Validate Policy**:
```
Check if policy POL-123456 is active and valid
```

**Get Claim Status**:
```
What is the status of claim CLM-2024-001?
```

**List Claims**:
```
Show me all pending claims
```

**High Risk Claims**:
```
List claims with high fraud risk
```

---

## 📁 Project Structure

```
bedrock-insurance-claims/
├── frontend/           ← START HERE (Web UI)
├── agent-runtime/      ← AI Agent
├── claims-lambda/      ← Business Logic
├── gateway/            ← API Gateway
├── setup/              ← AWS Resources
└── deploy_all.sh       ← One-command deploy
```

---

## 🎨 Frontend Features

### Visual Design
- **Purple Gradient Theme**: Modern and professional
- **Real-time Chat**: WebSocket communication
- **Smart Formatting**: Auto-highlights claim IDs, amounts
- **Responsive**: Works on all devices

### Dashboard
- **User Info**: Agent avatar and name
- **Quick Actions**: Common tasks
- **Stats**: Active and pending claims
- **Menu**: Navigation options

### Message Types
- **User**: Purple gradient, right-aligned
- **Assistant**: White background, left-aligned
- **System**: Teal background
- **Error**: Red background

---

## 🔧 Configuration Files

### Frontend `.env`
```bash
AWS_REGION=us-west-2
AGENT_ARN=arn:aws:bedrock-agentcore:us-west-2:123456789012:runtime/insurance-claims-agent
HOST=127.0.0.1
PORT=8000
```

### Main `.env`
```bash
AWS_REGION=us-west-2
AWS_ACCOUNT_ID=123456789012
COGNITO_USERPOOL_ID=us-west-2_XXXXXXXXX
COGNITO_APP_CLIENT_ID=your-client-id
COGNITO_CLIENT_SECRET=your-client-secret
COGNITO_DOMAIN=your-domain.auth.us-west-2.amazoncognito.com
```

---

## 🐛 Troubleshooting

### Frontend Won't Start
```bash
# Check Python version
python --version  # Should be 3.12+

# Install dependencies
pip install -r requirements.txt

# Check .env file exists
ls .env
```

### WebSocket Connection Failed
- Verify AGENT_ARN is correct in frontend/.env
- Check AWS credentials are configured
- Ensure agent runtime is deployed

### Login Not Working
- Any username/password works in demo mode
- Check browser console (F12) for errors
- Clear browser cache and cookies

### Styling Not Loading
- Verify static/css/styles.css exists
- Check browser console for 404 errors
- Hard refresh (Ctrl+Shift+R)

---

## 📚 Documentation

- **README.md** - Main documentation
- **COMPLETE_SYSTEM.md** - Full architecture overview
- **FRONTEND_SUMMARY.md** - Frontend details
- **frontend/README.md** - Frontend-specific docs

---

## 🎯 Next Steps

### After Quick Start
1. ✅ Explore the chat interface
2. ✅ Try different queries
3. ✅ Check CloudWatch logs
4. ✅ Review DynamoDB tables
5. ✅ Customize the UI colors/branding

### For Production
1. Enable Cognito authentication
2. Use HTTPS with certificates
3. Configure proper CORS
4. Add rate limiting
5. Implement user management

---

## 💡 Tips

### Development
- Use `--reload` flag for hot reload: `uvicorn main:app --reload`
- Check browser console (F12) for errors
- Monitor CloudWatch logs for backend issues

### Customization
- **Colors**: Edit `static/css/styles.css` `:root` variables
- **Branding**: Change logo/title in `templates/chat.html`
- **Stats**: Update hardcoded values or fetch from DynamoDB

### Performance
- WebSocket provides instant responses
- DynamoDB queries are <100ms
- Agent responses typically 2-3 seconds

---

## 🎉 Success!

You should now see:
- ✅ Professional login page with purple gradient
- ✅ Chat interface with sidebar and main area
- ✅ Real-time messaging with typing indicators
- ✅ Smart formatting for claim IDs and amounts
- ✅ Working AI assistant (if backend deployed)

**Enjoy your insurance claims processing system!** 🛡️
