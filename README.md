# Insurance Claims Processing - Bedrock AgentCore

Modern insurance claims processing system using AWS Bedrock AgentCore, DynamoDB, and Lambda.

## Architecture
- **Agent Runtime**: Bedrock AgentCore with Strands SDK + Claude 3 Sonnet
- **Gateway**: Bedrock Gateway with Cognito JWT authentication
- **Storage**: DynamoDB (3 tables: claims, customers, policies)
- **Compute**: Lambda with 4 MCP tools
- **Frontend**: FastAPI + WebSocket chat interface

## Prerequisites
- AWS Account with Bedrock access
- Python 3.12+
- Docker (for agent runtime build)
- AWS CLI configured

## Quick Start

### 1. Clone Repository
```bash
git clone <your-repo-url>
cd bedrock-insurance-claims
```

### 2. Set AWS Credentials
```bash
export AWS_REGION=us-east-1
export AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
```

### 3. Deploy Infrastructure
```bash
chmod +x deploy_all.sh
./deploy_all.sh
```

### 4. Load Sample Data
```bash
cd setup
python load_sample_data.py
```

### 5. Run Frontend
```bash
cd frontend
pip install -r requirements.txt
python main.py
```

Access at: http://localhost:8000

## Project Structure
```
bedrock-insurance-claims/
├── agent-runtime/          # Bedrock AgentCore runtime with Strands SDK
├── claims-lambda/          # Lambda with 4 MCP tools
├── frontend/               # FastAPI + WebSocket UI
├── gateway/                # Bedrock Gateway setup
├── setup/                  # Infrastructure creation scripts
└── deploy_all.sh           # Orchestration script
```

## Sample Data
- 5 claims ($15K-$85K)
- 5 customers
- 5 policies
- 1 high-risk fraud case (CLM-2024-003)

## Agent Capabilities
1. Fraud risk analysis
2. Policy validation
3. Claim status lookup
4. Claims filtering by status
5. Conversational intelligence
6. Real-time processing
7. Memory management (50 messages)

## Documentation
- [Agent Capabilities](AGENT_CAPABILITIES.md)
- [Architecture Visual](ARCHITECTURE_VISUAL.md)
- [Agent Flow](AGENT_FLOW_EXPLAINED.md)
- [Data Analysis](DATA_ANALYSIS.md)
- [EKS Comparison](COMPARISON_WITH_EKS.md)
