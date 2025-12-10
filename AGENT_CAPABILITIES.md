# Insurance Claims Agent - Capabilities & Architecture

## 🤖 Agent Capabilities

### What the Agent Can Do

#### 1. Fraud Risk Analysis 🔍
**Capability**: Analyze insurance claims for fraud indicators

**How it works**:
- Examines claim amount vs policy limit
- Checks customer claim history
- Analyzes reporting delays
- Reviews premium payment status
- Calculates risk score (0-1.0)

**Example Query**:
```
"Check fraud risk for claim CLM-2024-003"
```

**Agent Response**:
```
⚠️ HIGH FRAUD RISK DETECTED (Score: 0.78)

Red Flags Identified:
• Claim amount ($85,000) exceeds policy limit ($50,000)
• Delayed reporting (2 days after incident)
• Customer has 3 previous claims (high frequency)
• Premium payments are delinquent

Recommendation: Detailed investigation required
Priority: URGENT
```

**Data Sources**:
- Claims table (amount, dates)
- Policies table (limit, premium status)
- Customers table (claim history, risk profile)

---

#### 2. Policy Coverage Validation ✅
**Capability**: Verify if a policy is active and valid

**How it works**:
- Checks policy status (active/expired/cancelled)
- Validates effective dates
- Confirms premium payments current
- Verifies coverage types

**Example Query**:
```
"Validate policy POL-345678 for claim CLM-2024-003"
```

**Agent Response**:
```
⚠️ POLICY VALIDATION ISSUES

Policy Status: Active
Coverage: Collision ($50,000 limit)
Effective: 2024-01-01 to 2025-01-01

Issues Found:
• Premium payments are DELINQUENT
• Claim amount ($85,000) EXCEEDS policy limit ($50,000)

Recommendation: Deny claim or require premium payment before processing
```

**Data Sources**:
- Policies table (status, dates, limits, premium)

---

#### 3. Claim Status Retrieval 📋
**Capability**: Get detailed information about any claim

**How it works**:
- Retrieves complete claim record
- Shows customer information
- Displays policy details
- Provides fraud score and status

**Example Query**:
```
"What is the status of claim CLM-2024-001?"
```

**Agent Response**:
```
📋 CLAIM DETAILS

Claim ID: CLM-2024-001
Status: Submitted
Priority: Normal

Customer: John Smith
Email: john.smith@example.com
Phone: +1-555-0101

Incident:
• Type: Collision
• Date: 2024-01-15
• Location: Main St & Oak Ave, Springfield
• Description: Vehicle collision at intersection. Airbags deployed.

Financial:
• Claim Amount: $15,000.00
• Policy: POL-123456 (Active)
• Policy Limit: $100,000
• Deductible: $500

Risk Assessment:
• Fraud Score: 0.15 (LOW)
• Recommendation: Standard processing
```

**Data Sources**:
- Claims table (all fields)

---

#### 4. Claims List & Filtering 📊
**Capability**: Query and filter claims by various criteria

**How it works**:
- Lists all claims or filters by status
- Sorts by fraud score, amount, date
- Identifies high-priority cases
- Provides summary statistics

**Example Query**:
```
"List all high-risk claims"
```

**Agent Response**:
```
🚨 HIGH-RISK CLAIMS (Fraud Score > 0.7)

1. CLM-2024-003 - Mike Wilson
   Amount: $85,000 | Score: 0.78 | Status: Under Investigation
   Issues: Exceeds limit, delayed reporting, frequent claimant

Total High-Risk Claims: 1
Total Amount at Risk: $85,000
Recommendation: Prioritize investigation
```

**Example Query**:
```
"Show all pending claims"
```

**Agent Response**:
```
📋 PENDING CLAIMS (Status: Submitted)

1. CLM-2024-001 - John Smith
   Amount: $15,000 | Type: Collision | Score: 0.15 (Low)

2. CLM-2024-004 - Lisa Davis
   Amount: $25,000 | Type: Theft | Score: 0.22 (Low)

Total Pending: 2 claims
Total Amount: $40,000
Average Processing Time: 2 days
```

**Data Sources**:
- Claims table (with GSI filtering)

---

#### 5. Conversational Intelligence 💬
**Capability**: Natural language understanding and context awareness

**How it works**:
- Understands insurance terminology
- Maintains conversation context (50 messages)
- Asks clarifying questions
- Provides explanations in plain language

**Example Conversation**:
```
Agent: "Show me claims for customer CUST-003"

AI: I found 1 claim for customer CUST-003 (Mike Wilson):
    CLM-2024-003 - $85,000 collision claim with high fraud risk.
    Would you like me to analyze this claim in detail?

Agent: "Yes, what makes it high risk?"

AI: This claim has several red flags:
    1. Amount exceeds policy limit by $35,000
    2. Customer has filed 3 claims in the past year
    3. Incident was reported 2 days late
    4. Premium payments are overdue
    
    I recommend a detailed investigation before approval.

Agent: "What's the customer's history?"

AI: Customer CUST-003 (Mike Wilson) has a HIGH-RISK profile:
    • Customer since: 2021-03-20
    • Previous claims: 3
    • Risk profile: High
    • Current policy: POL-345678 (Delinquent)
```

**Features**:
- Context retention across messages
- Follow-up question handling
- Multi-turn conversations
- Clarification requests

---

#### 6. Real-Time Processing ⚡
**Capability**: Instant analysis and responses

**How it works**:
- WebSocket connection for real-time chat
- Streaming responses from Claude 3 Sonnet
- Sub-second database queries
- Immediate fraud scoring

**Performance**:
- Response time: 2-3 seconds
- Database queries: < 100ms
- WebSocket latency: < 100ms
- Concurrent users: Scales automatically

---

#### 7. Memory & Context Management 🧠
**Capability**: Remember conversation history and maintain context

**How it works**:
- Stores last 50 messages in memory
- Uses sliding window of 25 messages for context
- Tracks claim IDs, policy numbers mentioned
- Maintains session across page refreshes

**Example**:
```
Agent: "Check claim CLM-2024-003"
AI: [Provides details about high-risk claim]

Agent: "What about the customer?"
AI: [Remembers we're talking about CUST-003, provides customer details]

Agent: "And their policy?"
AI: [Remembers policy POL-345678, provides policy details]
```

---

## 🏗️ Complete Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    INSURANCE AGENT (Human)                       │
│                  Uses web browser to interact                    │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ HTTPS / WebSocket
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                         FRONTEND LAYER                           │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ FastAPI Web Application                                   │  │
│  │ • Real-time chat interface (WebSocket)                    │  │
│  │ • Session management & authentication                     │  │
│  │ • Message formatting & display                            │  │
│  │ • Purple gradient UI with smart highlighting             │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ boto3.invoke_agent_runtime()
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      AI AGENT LAYER                              │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ Bedrock AgentCore Runtime (Docker Container)             │  │
│  │                                                           │  │
│  │  ┌─────────────────────────────────────────────────┐    │  │
│  │  │ Strands SDK                                      │    │  │
│  │  │ • Claude 3 Sonnet (LLM)                         │    │  │
│  │  │ • Natural language understanding                │    │  │
│  │  │ • Tool selection & orchestration                │    │  │
│  │  └─────────────────────────────────────────────────┘    │  │
│  │                                                           │  │
│  │  ┌─────────────────────────────────────────────────┐    │  │
│  │  │ Memory Management                                │    │  │
│  │  │ • InMemoryConversationMemory (50 messages)      │    │  │
│  │  │ • SlidingWindowManager (25 message context)     │    │  │
│  │  │ • Session persistence                           │    │  │
│  │  └─────────────────────────────────────────────────┘    │  │
│  │                                                           │  │
│  │  ┌─────────────────────────────────────────────────┐    │  │
│  │  │ MCP Client                                       │    │  │
│  │  │ • Connects to Gateway                           │    │  │
│  │  │ • Invokes tools via MCP protocol                │    │  │
│  │  │ • Handles responses                             │    │  │
│  │  └─────────────────────────────────────────────────┘    │  │
│  │                                                           │  │
│  │  ┌─────────────────────────────────────────────────┐    │  │
│  │  │ Observability                                    │    │  │
│  │  │ • OpenTelemetry instrumentation                 │    │  │
│  │  │ • Metrics, logs, traces                         │    │  │
│  │  └─────────────────────────────────────────────────┘    │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ MCP Protocol + Cognito JWT
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    AUTHENTICATION LAYER                          │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ Cognito Identity Provider                                 │  │
│  │ • OAuth2 credential provider                             │  │
│  │ • JWT token generation                                   │  │
│  │ • Workload identity for agent                            │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ JWT Validation
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                       GATEWAY LAYER                              │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ Bedrock Gateway                                           │  │
│  │ • JWT authentication & authorization                      │  │
│  │ • MCP protocol routing                                    │  │
│  │ • Request/response transformation                         │  │
│  │ • CloudWatch vended logs                                  │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ MCP Tool Invocation
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      BUSINESS LOGIC LAYER                        │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ Lambda Function (MCP Tools)                               │  │
│  │                                                           │  │
│  │  Tool 1: analyze_fraud_risk                              │  │
│  │  • Calculate fraud score (0-1.0)                         │  │
│  │  • Check amount vs limit                                 │  │
│  │  • Analyze claim history                                 │  │
│  │  • Review premium status                                 │  │
│  │                                                           │  │
│  │  Tool 2: validate_policy_coverage                        │  │
│  │  • Check policy status                                   │  │
│  │  • Validate dates                                        │  │
│  │  • Confirm premium current                               │  │
│  │                                                           │  │
│  │  Tool 3: get_claim_status                                │  │
│  │  • Retrieve claim details                                │  │
│  │  • Format response                                       │  │
│  │                                                           │  │
│  │  Tool 4: list_claims                                     │  │
│  │  • Query with filters                                    │  │
│  │  • Sort and paginate                                     │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ boto3 DynamoDB SDK
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                        DATA LAYER                                │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │ Claims Table │  │Customers Tbl │  │ Policies Tbl │         │
│  │              │  │              │  │              │         │
│  │ PK: claim_id │  │PK: cust_id   │  │PK: policy_no │         │
│  │ GSI: status  │  │              │  │              │         │
│  │              │  │              │  │              │         │
│  │ • claim_amt  │  │ • risk_prof  │  │ • limit      │         │
│  │ • fraud_scr  │  │ • prev_clms  │  │ • premium    │         │
│  │ • status     │  │ • email      │  │ • status     │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🔄 Request Flow Example

### Scenario: Agent asks "Check fraud risk for claim CLM-2024-003"

```
1. USER INPUT
   ├─ Agent types in chat: "Check fraud risk for claim CLM-2024-003"
   └─ Frontend captures message

2. FRONTEND PROCESSING
   ├─ WebSocket sends message to backend
   ├─ FastAPI receives message
   └─ Calls boto3.invoke_agent_runtime()

3. AGENT RUNTIME
   ├─ Strands SDK receives prompt
   ├─ Claude 3 Sonnet analyzes request
   ├─ Determines need for "analyze_fraud_risk" tool
   ├─ Checks conversation memory (last 25 messages)
   └─ Prepares MCP tool call

4. AUTHENTICATION
   ├─ Agent requests access token
   ├─ Cognito validates workload identity
   ├─ Issues JWT token
   └─ Token attached to MCP request

5. GATEWAY ROUTING
   ├─ Bedrock Gateway receives MCP request
   ├─ Validates JWT token
   ├─ Logs request to CloudWatch
   └─ Routes to Lambda function

6. BUSINESS LOGIC
   ├─ Lambda receives tool call: analyze_fraud_risk(claim_id="CLM-2024-003")
   ├─ Queries DynamoDB:
   │   ├─ Get claim from claims table
   │   ├─ Get policy from policies table
   │   └─ Get customer from customers table
   ├─ Calculates fraud score:
   │   ├─ Amount ($85K) > Limit ($50K) → +0.3
   │   ├─ Previous claims (3) > 2 → +0.2
   │   ├─ Premium delinquent → +0.2
   │   └─ Delayed reporting → +0.08
   │   └─ Total: 0.78 (HIGH RISK)
   └─ Returns structured response

7. RESPONSE PROCESSING
   ├─ Gateway forwards response to Agent
   ├─ Agent receives tool result
   ├─ Claude 3 Sonnet formats natural language response
   ├─ Stores in conversation memory
   └─ Streams response back to frontend

8. FRONTEND DISPLAY
   ├─ WebSocket receives streaming response
   ├─ Parses and formats message
   ├─ Highlights "CLM-2024-003" in green
   ├─ Highlights "$85,000" in orange
   ├─ Shows typing indicator during processing
   └─ Displays final formatted response

9. USER SEES
   ⚠️ HIGH FRAUD RISK DETECTED (Score: 0.78)
   
   Red Flags Identified:
   • Claim amount ($85,000) exceeds policy limit ($50,000)
   • Delayed reporting (2 days after incident)
   • Customer has 3 previous claims (high frequency)
   • Premium payments are delinquent
   
   Recommendation: Detailed investigation required
   Priority: URGENT

Total Time: ~2-3 seconds
```

---

## 🎯 Agent Intelligence Features

### 1. Tool Selection
- **Automatic**: Agent decides which tool to use based on query
- **Multi-tool**: Can chain multiple tools in one conversation
- **Fallback**: Handles cases where no tool is needed

### 2. Context Awareness
- **Memory**: Remembers last 50 messages
- **Window**: Uses last 25 for active context
- **References**: Tracks claim IDs, policy numbers mentioned

### 3. Natural Language
- **Understanding**: Interprets insurance terminology
- **Generation**: Produces clear, professional responses
- **Formatting**: Structures data for readability

### 4. Error Handling
- **Graceful**: Handles missing data elegantly
- **Informative**: Explains what went wrong
- **Recoverable**: Suggests next steps

---

## 📊 Performance Metrics

| Metric | Value |
|--------|-------|
| Response Time | 2-3 seconds |
| Database Query | < 100ms |
| WebSocket Latency | < 100ms |
| Memory Capacity | 50 messages |
| Context Window | 25 messages |
| Concurrent Users | Auto-scales |
| Fraud Detection Accuracy | Based on rules + ML |
| Tool Invocation Time | < 500ms |

---

## 🎉 Summary

**The agent is a sophisticated AI assistant that**:

1. ✅ Analyzes fraud risk with 4-factor scoring
2. ✅ Validates policy coverage and status
3. ✅ Retrieves detailed claim information
4. ✅ Lists and filters claims by criteria
5. ✅ Maintains conversation context (50 messages)
6. ✅ Responds in natural language
7. ✅ Processes requests in real-time (2-3s)
8. ✅ Scales automatically with demand
9. ✅ Logs all actions for audit
10. ✅ Authenticates securely with Cognito

**Powered by**:
- Claude 3 Sonnet (LLM)
- Bedrock AgentCore (Runtime)
- MCP Protocol (Tool integration)
- DynamoDB (Data storage)
- Cognito (Authentication)
- CloudWatch (Observability)

**Ready to process insurance claims with AI!** 🛡️🤖
