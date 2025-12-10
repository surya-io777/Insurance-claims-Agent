# Visual Architecture Diagram

## 🏗️ Complete System Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                                                                              │
│                         INSURANCE AGENT (Human User)                         │
│                                                                              │
│  "Check fraud risk for claim CLM-2024-003"                                  │
│                                                                              │
└──────────────────────────────────┬──────────────────────────────────────────┘
                                   │
                                   │ HTTPS / WebSocket
                                   │ (Real-time bidirectional)
                                   ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                                                                              │
│                            FRONTEND LAYER                                    │
│                         (FastAPI + WebSocket)                                │
│                                                                              │
│  ┌────────────────────────────────────────────────────────────────────┐    │
│  │  Web Interface (http://localhost:8000)                             │    │
│  │                                                                     │    │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐            │    │
│  │  │ Login Page   │  │ Chat UI      │  │ Dashboard    │            │    │
│  │  │ • Agent ID   │  │ • Messages   │  │ • Stats      │            │    │
│  │  │ • Password   │  │ • Typing     │  │ • Actions    │            │    │
│  │  └──────────────┘  └──────────────┘  └──────────────┘            │    │
│  │                                                                     │    │
│  │  Features:                                                          │    │
│  │  • Purple gradient theme                                           │    │
│  │  • Real-time WebSocket chat                                        │    │
│  │  • Smart highlighting (CLM-XXX, $XXX)                              │    │
│  │  • Session management                                              │    │
│  └────────────────────────────────────────────────────────────────────┘    │
│                                                                              │
└──────────────────────────────────┬──────────────────────────────────────────┘
                                   │
                                   │ boto3.invoke_agent_runtime()
                                   │ (AWS SDK call)
                                   ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                                                                              │
│                          AI AGENT RUNTIME LAYER                              │
│                    (Bedrock AgentCore - Docker Container)                    │
│                                                                              │
│  ┌────────────────────────────────────────────────────────────────────┐    │
│  │                                                                     │    │
│  │  ┌─────────────────────────────────────────────────────────┐      │    │
│  │  │ Claude 3 Sonnet (LLM Brain)                             │      │    │
│  │  │ • Natural language understanding                        │      │    │
│  │  │ • Intent recognition                                    │      │    │
│  │  │ • Response generation                                   │      │    │
│  │  │ • Tool selection logic                                  │      │    │
│  │  └─────────────────────────────────────────────────────────┘      │    │
│  │                              ▲                                     │    │
│  │                              │                                     │    │
│  │  ┌───────────────────────────┴─────────────────────────────┐      │    │
│  │  │ Strands SDK (Orchestration)                             │      │    │
│  │  │ • Manages LLM interactions                              │      │    │
│  │  │ • Handles tool invocations                              │      │    │
│  │  │ • Streams responses                                     │      │    │
│  │  └─────────────────────────────────────────────────────────┘      │    │
│  │                                                                     │    │
│  │  ┌─────────────────────────────────────────────────────────┐      │    │
│  │  │ Memory Management                                        │      │    │
│  │  │ • InMemoryConversationMemory (50 messages)              │      │    │
│  │  │ • SlidingWindowManager (25 message context)             │      │    │
│  │  │ • Session persistence                                   │      │    │
│  │  └─────────────────────────────────────────────────────────┘      │    │
│  │                                                                     │    │
│  │  ┌─────────────────────────────────────────────────────────┐      │    │
│  │  │ MCP Client                                               │      │    │
│  │  │ • Connects to Gateway                                   │      │    │
│  │  │ • Invokes tools via MCP protocol                        │      │    │
│  │  │ • Handles tool responses                                │      │    │
│  │  └─────────────────────────────────────────────────────────┘      │    │
│  │                                                                     │    │
│  │  ┌─────────────────────────────────────────────────────────┐      │    │
│  │  │ Observability (OpenTelemetry)                           │      │    │
│  │  │ • Logs → CloudWatch                                     │      │    │
│  │  │ • Metrics → CloudWatch                                  │      │    │
│  │  │ • Traces → X-Ray                                        │      │    │
│  │  └─────────────────────────────────────────────────────────┘      │    │
│  │                                                                     │    │
│  └────────────────────────────────────────────────────────────────────┘    │
│                                                                              │
└──────────────────────────────────┬──────────────────────────────────────────┘
                                   │
                                   │ MCP Protocol + JWT Token
                                   │ (Authenticated request)
                                   ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                                                                              │
│                        AUTHENTICATION LAYER                                  │
│                      (Cognito Identity Provider)                             │
│                                                                              │
│  ┌────────────────────────────────────────────────────────────────────┐    │
│  │ OAuth2 Credential Provider                                         │    │
│  │                                                                     │    │
│  │  1. Agent requests access token                                    │    │
│  │  2. Cognito validates workload identity                            │    │
│  │  3. Issues JWT token                                               │    │
│  │  4. Token attached to all MCP requests                             │    │
│  │                                                                     │    │
│  │  Configuration:                                                     │    │
│  │  • Issuer: Cognito User Pool                                       │    │
│  │  • Client ID: App Client                                           │    │
│  │  • Token endpoint: /oauth2/token                                   │    │
│  └────────────────────────────────────────────────────────────────────┘    │
│                                                                              │
└──────────────────────────────────┬──────────────────────────────────────────┘
                                   │
                                   │ JWT Validation
                                   │ (Verify token signature & claims)
                                   ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                                                                              │
│                            GATEWAY LAYER                                     │
│                          (Bedrock Gateway)                                   │
│                                                                              │
│  ┌────────────────────────────────────────────────────────────────────┐    │
│  │ Request Processing Pipeline                                        │    │
│  │                                                                     │    │
│  │  1. Receive MCP request from Agent                                 │    │
│  │  2. Validate JWT token (signature, expiry, audience)               │    │
│  │  3. Authorize request (check permissions)                          │    │
│  │  4. Route to appropriate Lambda target                             │    │
│  │  5. Transform request to Lambda format                             │    │
│  │  6. Log request to CloudWatch (vended logs)                        │    │
│  │  7. Receive Lambda response                                        │    │
│  │  8. Transform response to MCP format                               │    │
│  │  9. Return to Agent                                                │    │
│  │                                                                     │    │
│  │  Features:                                                          │    │
│  │  • MCP protocol support                                            │    │
│  │  • JWT authentication                                              │    │
│  │  • CloudWatch vended logs                                          │    │
│  │  • Request/response transformation                                 │    │
│  └────────────────────────────────────────────────────────────────────┘    │
│                                                                              │
└──────────────────────────────────┬──────────────────────────────────────────┘
                                   │
                                   │ MCP Tool Invocation
                                   │ (JSON-RPC format)
                                   ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                                                                              │
│                        BUSINESS LOGIC LAYER                                  │
│                          (Lambda Function)                                   │
│                                                                              │
│  ┌────────────────────────────────────────────────────────────────────┐    │
│  │ MCP Tools Implementation                                           │    │
│  │                                                                     │    │
│  │  ┌──────────────────────────────────────────────────────────┐     │    │
│  │  │ Tool 1: analyze_fraud_risk                               │     │    │
│  │  │                                                           │     │    │
│  │  │ Input: claim_id, amount, description                     │     │    │
│  │  │                                                           │     │    │
│  │  │ Logic:                                                    │     │    │
│  │  │ 1. Get claim from DynamoDB                               │     │    │
│  │  │ 2. Get policy (check limit)                              │     │    │
│  │  │ 3. Get customer (check history)                          │     │    │
│  │  │ 4. Calculate fraud score:                                │     │    │
│  │  │    • Amount > Limit? +0.3                                │     │    │
│  │  │    • Previous claims > 2? +0.2                           │     │    │
│  │  │    • Premium delinquent? +0.2                            │     │    │
│  │  │    • Delayed reporting? +0.08                            │     │    │
│  │  │    • Suspicious keywords? +0.1                           │     │    │
│  │  │ 5. Return score + reasoning                              │     │    │
│  │  │                                                           │     │    │
│  │  │ Output: {score: 0.78, risk: "high", reasons: [...]}     │     │    │
│  │  └──────────────────────────────────────────────────────────┘     │    │
│  │                                                                     │    │
│  │  ┌──────────────────────────────────────────────────────────┐     │    │
│  │  │ Tool 2: validate_policy_coverage                         │     │    │
│  │  │                                                           │     │    │
│  │  │ Input: policy_number                                     │     │    │
│  │  │                                                           │     │    │
│  │  │ Logic:                                                    │     │    │
│  │  │ 1. Get policy from DynamoDB                              │     │    │
│  │  │ 2. Check status (active/expired/cancelled)               │     │    │
│  │  │ 3. Validate dates (effective/expiration)                 │     │    │
│  │  │ 4. Check premium current                                 │     │    │
│  │  │ 5. Return validation result                              │     │    │
│  │  │                                                           │     │    │
│  │  │ Output: {valid: true/false, issues: [...]}               │     │    │
│  │  └──────────────────────────────────────────────────────────┘     │    │
│  │                                                                     │    │
│  │  ┌──────────────────────────────────────────────────────────┐     │    │
│  │  │ Tool 3: get_claim_status                                 │     │    │
│  │  │                                                           │     │    │
│  │  │ Input: claim_id                                          │     │    │
│  │  │                                                           │     │    │
│  │  │ Logic:                                                    │     │    │
│  │  │ 1. Get claim from DynamoDB                               │     │    │
│  │  │ 2. Format all fields                                     │     │    │
│  │  │ 3. Return complete claim details                         │     │    │
│  │  │                                                           │     │    │
│  │  │ Output: {claim_id, amount, status, customer, ...}        │     │    │
│  │  └──────────────────────────────────────────────────────────┘     │    │
│  │                                                                     │    │
│  │  ┌──────────────────────────────────────────────────────────┐     │    │
│  │  │ Tool 4: list_claims                                      │     │    │
│  │  │                                                           │     │    │
│  │  │ Input: status (optional), limit (optional)               │     │    │
│  │  │                                                           │     │    │
│  │  │ Logic:                                                    │     │    │
│  │  │ 1. Query DynamoDB (use GSI if filtering by status)       │     │    │
│  │  │ 2. Sort by fraud_score or date                           │     │    │
│  │  │ 3. Apply limit                                           │     │    │
│  │  │ 4. Return list of claims                                 │     │    │
│  │  │                                                           │     │    │
│  │  │ Output: {claims: [...], count: N}                        │     │    │
│  │  └──────────────────────────────────────────────────────────┘     │    │
│  │                                                                     │    │
│  └────────────────────────────────────────────────────────────────────┘    │
│                                                                              │
└──────────────────────────────────┬──────────────────────────────────────────┘
                                   │
                                   │ boto3 DynamoDB SDK
                                   │ (get_item, query, scan)
                                   ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                                                                              │
│                            DATA LAYER                                        │
│                           (DynamoDB)                                         │
│                                                                              │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐         │
│  │  Claims Table    │  │ Customers Table  │  │  Policies Table  │         │
│  │                  │  │                  │  │                  │         │
│  │ PK: claim_id     │  │ PK: customer_id  │  │ PK: policy_no    │         │
│  │ GSI: status      │  │                  │  │                  │         │
│  │                  │  │                  │  │                  │         │
│  │ Fields:          │  │ Fields:          │  │ Fields:          │         │
│  │ • policy_number  │  │ • first_name     │  │ • customer_id    │         │
│  │ • customer_id    │  │ • last_name      │  │ • policy_type    │         │
│  │ • claim_amount   │  │ • email          │  │ • policy_limit   │         │
│  │ • claim_type     │  │ • phone          │  │ • deductible     │         │
│  │ • incident_date  │  │ • risk_profile   │  │ • premium_amt    │         │
│  │ • status         │  │ • prev_claims    │  │ • status         │         │
│  │ • fraud_score    │  │ • customer_since │  │ • premium_curr   │         │
│  │ • description    │  │                  │  │ • effective_dt   │         │
│  │ • created_at     │  │                  │  │ • expiration_dt  │         │
│  │ • updated_at     │  │                  │  │                  │         │
│  │                  │  │                  │  │                  │         │
│  │ Sample:          │  │ Sample:          │  │ Sample:          │         │
│  │ CLM-2024-001     │  │ CUST-001         │  │ POL-123456       │         │
│  │ $15,000          │  │ John Smith       │  │ $100,000 limit   │         │
│  │ Score: 0.15      │  │ Low risk         │  │ Active           │         │
│  │                  │  │ 1 prev claim     │  │ Premium current  │         │
│  └──────────────────┘  └──────────────────┘  └──────────────────┘         │
│                                                                              │
│  Relationships:                                                              │
│  Customer (1) ──→ Policies (N) ──→ Claims (N)                              │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

## 🔄 Data Flow Example

### Query: "Check fraud risk for claim CLM-2024-003"

```
Step 1: USER INPUT
┌─────────────────────────────────────┐
│ Agent types in chat interface       │
│ "Check fraud risk for CLM-2024-003" │
└─────────────────┬───────────────────┘
                  │
                  ▼
Step 2: FRONTEND
┌─────────────────────────────────────┐
│ WebSocket sends to FastAPI          │
│ FastAPI calls invoke_agent_runtime()│
└─────────────────┬───────────────────┘
                  │
                  ▼
Step 3: AGENT RUNTIME
┌─────────────────────────────────────┐
│ Claude 3 Sonnet analyzes query      │
│ Decides to use analyze_fraud_risk   │
│ Checks memory (last 25 messages)    │
│ Prepares MCP tool call              │
└─────────────────┬───────────────────┘
                  │
                  ▼
Step 4: AUTHENTICATION
┌─────────────────────────────────────┐
│ Agent requests JWT from Cognito     │
│ Cognito validates & issues token    │
│ Token attached to MCP request       │
└─────────────────┬───────────────────┘
                  │
                  ▼
Step 5: GATEWAY
┌─────────────────────────────────────┐
│ Validates JWT token                 │
│ Logs to CloudWatch                  │
│ Routes to Lambda                    │
└─────────────────┬───────────────────┘
                  │
                  ▼
Step 6: LAMBDA (Business Logic)
┌─────────────────────────────────────┐
│ Query 1: Get claim CLM-2024-003     │
│   → Amount: $85,000                 │
│   → Status: Under investigation     │
│                                     │
│ Query 2: Get policy POL-345678      │
│   → Limit: $50,000                  │
│   → Premium: Delinquent             │
│                                     │
│ Query 3: Get customer CUST-003      │
│   → Previous claims: 3              │
│   → Risk profile: High              │
│                                     │
│ Calculate fraud score:              │
│   Amount > Limit: +0.3              │
│   Prev claims > 2: +0.2             │
│   Premium delinquent: +0.2          │
│   Delayed reporting: +0.08          │
│   Total: 0.78 (HIGH RISK)           │
└─────────────────┬───────────────────┘
                  │
                  ▼
Step 7: RESPONSE
┌─────────────────────────────────────┐
│ Lambda returns structured data      │
│ Gateway forwards to Agent           │
│ Claude formats natural language     │
│ Agent streams to Frontend           │
│ Frontend displays with formatting   │
└─────────────────┬───────────────────┘
                  │
                  ▼
Step 8: USER SEES
┌─────────────────────────────────────┐
│ ⚠️ HIGH FRAUD RISK (Score: 0.78)    │
│                                     │
│ Red Flags:                          │
│ • Amount exceeds limit              │
│ • Delayed reporting                 │
│ • Frequent claimant                 │
│ • Premium delinquent                │
│                                     │
│ Recommendation: Investigation       │
└─────────────────────────────────────┘

Total Time: ~2-3 seconds
```

---

## 🎯 Key Architecture Principles

1. **Serverless**: No servers to manage (Lambda, DynamoDB, Bedrock)
2. **Scalable**: Auto-scales with demand
3. **Secure**: JWT authentication, IAM roles, encryption
4. **Observable**: CloudWatch logs, metrics, traces
5. **Maintainable**: Separate layers, clear responsibilities
6. **Cost-effective**: Pay per use, no idle resources

**This architecture is production-ready!** 🚀
