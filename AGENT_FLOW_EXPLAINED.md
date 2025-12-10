# Agent Flow - Step-by-Step Explanation

## 🔄 Complete Agent Flow

### Scenario: Agent asks "Check fraud risk for claim CLM-2024-003"

---

## Step 1: User Input 👤

**What happens**:
- Insurance agent types query in chat interface
- Frontend captures the message

**Technical details**:
```javascript
// User types in textarea
userInput.value = "Check fraud risk for claim CLM-2024-003"

// User clicks Send button or presses Enter
sendButton.click()
```

**Output**: Message ready to send

---

## Step 2: Frontend Processing 🌐

**What happens**:
- WebSocket sends message to backend
- FastAPI receives the message
- Calls AWS SDK to invoke agent

**Technical details**:
```python
# frontend/main.py
@app.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    # Receive message from browser
    data = await websocket.receive_text()
    user_message = data.strip()
    
    # Call Bedrock AgentCore
    agentcore_client = boto3.client('bedrock-agentcore')
    response = agentcore_client.invoke_agent_runtime(
        agentRuntimeArn=AGENT_ARN,
        qualifier="DEFAULT",
        payload=json.dumps({"prompt": user_message})
    )
```

**Output**: Request sent to Bedrock AgentCore

---

## Step 3: Agent Runtime Receives Request 🤖

**What happens**:
- Bedrock AgentCore receives the prompt
- Strands SDK initializes processing
- Checks conversation memory for context

**Technical details**:
```python
# agent-runtime/insurance_agent_runtime.py

# Memory check
memory = InMemoryConversationMemory()
conversation_manager = SlidingWindowConversationManager(
    memory=memory,
    window_size=25  # Last 25 messages
)

# Get conversation history
history = conversation_manager.get_context()
# Returns: ["Previous message 1", "Previous message 2", ...]
```

**Output**: Context loaded, ready for LLM

---

## Step 4: Claude 3 Sonnet Analyzes Query 🧠

**What happens**:
- LLM receives prompt + conversation history
- Understands intent: "fraud risk analysis"
- Identifies claim ID: "CLM-2024-003"
- Decides which tool to use

**Technical details**:
```python
# Strands SDK sends to Claude 3 Sonnet
llm_input = {
    "prompt": "Check fraud risk for claim CLM-2024-003",
    "context": [last 25 messages],
    "available_tools": [
        "analyze_fraud_risk",
        "validate_policy_coverage",
        "get_claim_status",
        "list_claims"
    ]
}

# Claude 3 Sonnet reasoning:
# 1. User wants fraud risk analysis
# 2. Claim ID is CLM-2024-003
# 3. Need to use "analyze_fraud_risk" tool
# 4. Parameters: claim_id="CLM-2024-003"
```

**Output**: Tool selection decision made

---

## Step 5: Tool Invocation Prepared 🔧

**What happens**:
- Agent prepares MCP tool call
- Formats parameters
- Needs authentication token

**Technical details**:
```python
# MCP tool call format
tool_call = {
    "tool": "analyze_fraud_risk",
    "parameters": {
        "claim_id": "CLM-2024-003"
    }
}
```

**Output**: Tool call ready, needs authentication

---

## Step 6: Authentication Request 🔐

**What happens**:
- Agent requests access token from Cognito
- Uses workload identity credentials
- Receives JWT token

**Technical details**:
```python
# agent-runtime/access_token.py

@requires_access_token
def invoke_tool():
    # Try Bedrock AgentCore workload identity first
    try:
        token = get_bedrock_workload_token()
    except:
        # Fallback to direct Cognito OAuth
        token = get_cognito_oauth_token(
            client_id=COGNITO_CLIENT_ID,
            client_secret=COGNITO_CLIENT_SECRET,
            token_endpoint=COGNITO_TOKEN_URL
        )
    
    return token

# Token format (JWT):
# eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkFnZW50IiwiaWF0IjoxNTE2MjM5MDIyfQ...
```

**Output**: JWT token obtained

---

## Step 7: MCP Request to Gateway 📡

**What happens**:
- Agent sends MCP request with JWT token
- Gateway receives the request
- Validates authentication

**Technical details**:
```python
# MCP request format
mcp_request = {
    "jsonrpc": "2.0",
    "method": "tools/call",
    "params": {
        "name": "analyze_fraud_risk",
        "arguments": {
            "claim_id": "CLM-2024-003"
        }
    },
    "id": "request-123"
}

# HTTP headers
headers = {
    "Authorization": f"Bearer {jwt_token}",
    "Content-Type": "application/json"
}
```

**Output**: Authenticated request sent to Gateway

---

## Step 8: Gateway Validates & Routes 🚪

**What happens**:
- Gateway validates JWT token signature
- Checks token expiration and audience
- Logs request to CloudWatch
- Routes to Lambda function

**Technical details**:
```python
# gateway/create_gateway.py configuration

# JWT validation
jwt_config = {
    'issuer': 'https://cognito-idp.us-west-2.amazonaws.com/us-west-2_XXXXX',
    'audience': [COGNITO_CLIENT_ID],
    'algorithms': ['RS256']
}

# Validation steps:
# 1. Verify signature using Cognito public keys
# 2. Check exp (expiration) claim
# 3. Check aud (audience) claim
# 4. Check iss (issuer) claim

# If valid, route to Lambda
lambda_invoke(
    FunctionName='InsuranceClaimsLambda',
    Payload=mcp_request
)
```

**Output**: Request forwarded to Lambda

---

## Step 9: Lambda Receives Tool Call ⚡

**What happens**:
- Lambda function receives MCP request
- Parses tool name and parameters
- Routes to appropriate handler

**Technical details**:
```python
# claims-lambda/lambda_function.py

def lambda_handler(event, context):
    # Parse MCP request
    tool_name = event['params']['name']
    arguments = event['params']['arguments']
    
    # Route to handler
    if tool_name == 'analyze_fraud_risk':
        return analyze_fraud_risk(arguments)
    elif tool_name == 'validate_policy_coverage':
        return validate_policy_coverage(arguments)
    # ... other tools
```

**Output**: Routed to analyze_fraud_risk function

---

## Step 10: Fraud Analysis Logic 🔍

**What happens**:
- Queries DynamoDB for claim, policy, customer data
- Calculates fraud score based on multiple factors
- Prepares response

**Technical details**:
```python
def analyze_fraud_risk(arguments):
    claim_id = arguments['claim_id']  # "CLM-2024-003"
    
    # Query 1: Get claim details
    claim = claims_table.get_item(Key={'claim_id': claim_id})['Item']
    # Result: {
    #   claim_amount: 85000,
    #   policy_number: "POL-345678",
    #   customer_id: "CUST-003",
    #   incident_date: "2024-02-10",
    #   reported_date: "2024-02-12"
    # }
    
    # Query 2: Get policy details
    policy = policies_table.get_item(
        Key={'policy_number': claim['policy_number']}
    )['Item']
    # Result: {
    #   policy_limit: 50000,
    #   premium_current: False,
    #   status: "active"
    # }
    
    # Query 3: Get customer details
    customer = customers_table.get_item(
        Key={'customer_id': claim['customer_id']}
    )['Item']
    # Result: {
    #   previous_claims_count: 3,
    #   risk_profile: "high"
    # }
    
    # Calculate fraud score
    fraud_score = 0.0
    reasons = []
    
    # Factor 1: Amount vs Limit
    if claim['claim_amount'] > policy['policy_limit']:
        fraud_score += 0.3
        reasons.append(f"Claim amount (${claim['claim_amount']}) exceeds policy limit (${policy['policy_limit']})")
    
    # Factor 2: Previous claims
    if customer['previous_claims_count'] > 2:
        fraud_score += 0.2
        reasons.append(f"Customer has {customer['previous_claims_count']} previous claims (high frequency)")
    
    # Factor 3: Premium status
    if not policy['premium_current']:
        fraud_score += 0.2
        reasons.append("Premium payments are delinquent")
    
    # Factor 4: Reporting delay
    incident_date = datetime.strptime(claim['incident_date'], '%Y-%m-%d')
    reported_date = datetime.strptime(claim['reported_date'], '%Y-%m-%d')
    delay_days = (reported_date - incident_date).days
    if delay_days > 1:
        fraud_score += 0.08
        reasons.append(f"Delayed reporting ({delay_days} days after incident)")
    
    # Total score: 0.3 + 0.2 + 0.2 + 0.08 = 0.78
    
    # Determine risk level
    if fraud_score > 0.7:
        risk_level = "HIGH"
        recommendation = "Detailed investigation required"
        priority = "URGENT"
    elif fraud_score > 0.4:
        risk_level = "MEDIUM"
        recommendation = "Standard review required"
        priority = "HIGH"
    else:
        risk_level = "LOW"
        recommendation = "Standard processing"
        priority = "NORMAL"
    
    # Prepare response
    return {
        "claim_id": claim_id,
        "fraud_score": fraud_score,
        "risk_level": risk_level,
        "reasons": reasons,
        "recommendation": recommendation,
        "priority": priority
    }
```

**Output**: Fraud analysis complete

---

## Step 11: Lambda Returns Response 📤

**What happens**:
- Lambda formats response in MCP format
- Returns to Gateway

**Technical details**:
```python
# MCP response format
mcp_response = {
    "jsonrpc": "2.0",
    "result": {
        "claim_id": "CLM-2024-003",
        "fraud_score": 0.78,
        "risk_level": "HIGH",
        "reasons": [
            "Claim amount ($85,000) exceeds policy limit ($50,000)",
            "Customer has 3 previous claims (high frequency)",
            "Premium payments are delinquent",
            "Delayed reporting (2 days after incident)"
        ],
        "recommendation": "Detailed investigation required",
        "priority": "URGENT"
    },
    "id": "request-123"
}
```

**Output**: Structured response ready

---

## Step 12: Gateway Forwards Response 🔄

**What happens**:
- Gateway receives Lambda response
- Logs to CloudWatch
- Forwards to Agent Runtime

**Technical details**:
```python
# CloudWatch log entry
{
    "timestamp": "2024-01-16T10:30:45Z",
    "request_id": "request-123",
    "tool": "analyze_fraud_risk",
    "claim_id": "CLM-2024-003",
    "fraud_score": 0.78,
    "response_time_ms": 450
}
```

**Output**: Response sent back to Agent

---

## Step 13: Agent Formats Natural Language 📝

**What happens**:
- Claude 3 Sonnet receives tool result
- Formats into natural language response
- Adds context and explanations

**Technical details**:
```python
# Claude 3 Sonnet processing
tool_result = {
    "fraud_score": 0.78,
    "risk_level": "HIGH",
    "reasons": [...]
}

# LLM generates natural language
llm_output = """
⚠️ HIGH FRAUD RISK DETECTED (Score: 0.78)

Red Flags Identified:
• Claim amount ($85,000) exceeds policy limit ($50,000)
• Delayed reporting (2 days after incident)
• Customer has 3 previous claims (high frequency)
• Premium payments are delinquent

Recommendation: Detailed investigation required
Priority: URGENT
"""
```

**Output**: Human-readable response

---

## Step 14: Memory Update 💾

**What happens**:
- Agent stores conversation in memory
- Updates sliding window context

**Technical details**:
```python
# Update memory
memory.add_message({
    "role": "user",
    "content": "Check fraud risk for claim CLM-2024-003"
})

memory.add_message({
    "role": "assistant",
    "content": "⚠️ HIGH FRAUD RISK DETECTED (Score: 0.78)..."
})

# Memory now contains:
# [
#   ... (previous 48 messages),
#   {"role": "user", "content": "Check fraud risk..."},
#   {"role": "assistant", "content": "⚠️ HIGH FRAUD RISK..."}
# ]

# Sliding window keeps last 25 for context
context = memory.get_last_n_messages(25)
```

**Output**: Memory updated

---

## Step 15: Response Streaming 📡

**What happens**:
- Agent streams response back to Frontend
- Frontend receives chunks in real-time

**Technical details**:
```python
# Streaming response
for chunk in response_stream:
    # Parse chunk
    if chunk['type'] == 'contentBlockDelta':
        text = chunk['delta']['text']
        
        # Send to frontend via WebSocket
        await websocket.send_text(json.dumps({
            "chunk": text,
            "complete": False
        }))

# Final message
await websocket.send_text(json.dumps({
    "response": full_response,
    "complete": True
}))
```

**Output**: Response streaming to browser

---

## Step 16: Frontend Display 🎨

**What happens**:
- Frontend receives streaming response
- Formats and displays message
- Applies smart highlighting

**Technical details**:
```javascript
// Receive WebSocket message
ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    
    if (data.complete) {
        // Format response
        let formatted = formatContent(data.response);
        
        // Highlight claim IDs (green)
        formatted = formatted.replace(
            /CLM-\d{4}-\d{3}/g,
            '<span class="claim-id">$&</span>'
        );
        
        // Highlight amounts (orange)
        formatted = formatted.replace(
            /\$[\d,]+/g,
            '<span class="amount">$&</span>'
        );
        
        // Display message
        addMessage('assistant', formatted);
    }
};
```

**Output**: Formatted message displayed

---

## Step 17: User Sees Result 👁️

**What the agent sees**:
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

**Visual formatting**:
- "CLM-2024-003" → Green badge
- "$85,000" → Orange text
- "⚠️" → Warning icon
- "HIGH" → Red badge

---

## 📊 Complete Flow Summary

```
1. User Input (0ms)
   └─ "Check fraud risk for claim CLM-2024-003"

2. Frontend (50ms)
   └─ WebSocket → boto3.invoke_agent_runtime()

3. Agent Runtime (100ms)
   └─ Load memory → Send to Claude 3 Sonnet

4. LLM Analysis (500ms)
   └─ Understand intent → Select tool

5. Authentication (100ms)
   └─ Get JWT token from Cognito

6. Gateway (50ms)
   └─ Validate JWT → Route to Lambda

7. Lambda Execution (450ms)
   ├─ Query claims table (50ms)
   ├─ Query policies table (50ms)
   ├─ Query customers table (50ms)
   └─ Calculate fraud score (300ms)

8. Response Path (200ms)
   ├─ Lambda → Gateway (50ms)
   ├─ Gateway → Agent (50ms)
   ├─ Agent formats response (50ms)
   └─ Stream to Frontend (50ms)

9. Display (50ms)
   └─ Format → Highlight → Show

Total Time: ~1.5 seconds
```

---

## 🎯 Key Takeaways

1. **Conversational**: Agent maintains context across messages
2. **Intelligent**: Claude 3 Sonnet selects appropriate tools
3. **Secure**: JWT authentication at every step
4. **Fast**: Sub-second database queries, 2-3s total
5. **Observable**: CloudWatch logs every step
6. **Scalable**: Auto-scales with demand
7. **Memory**: Remembers last 50 messages
8. **Real-time**: WebSocket streaming for instant feedback

**This is how your AI agent processes every request!** 🤖✨
