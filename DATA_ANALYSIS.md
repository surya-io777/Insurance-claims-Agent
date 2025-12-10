# Data Analysis & Database Design

## 📊 Data Structure Analysis

### Why 3 Separate Tables?

**Design Decision**: Separate tables for Claims, Customers, and Policies instead of embedded documents.

**Reasons**:
1. **Data Normalization**: Avoid duplication (one customer can have multiple policies/claims)
2. **Independent Updates**: Update customer info without touching claims
3. **Access Patterns**: Different query patterns for each entity
4. **Scalability**: Each table can scale independently
5. **Security**: Fine-grained IAM permissions per table

---

## 🗄️ Table 1: insurance-claims

### Purpose
Store all insurance claim records with fraud analysis results.

### Schema
```json
{
  "claim_id": "CLM-2024-001",           // Primary Key (String)
  "policy_number": "POL-123456",        // Foreign Key to policies
  "customer_id": "CUST-001",            // Foreign Key to customers
  "customer_name": "John Smith",        // Denormalized for quick display
  "customer_email": "john@example.com", // Denormalized for notifications
  "customer_phone": "+1-555-0101",      // Denormalized for contact
  "claim_type": "collision",            // Type: collision, theft, water_damage, etc.
  "claim_amount": 15000.00,             // Decimal - claim value
  "incident_date": "2024-01-15",        // When incident occurred
  "reported_date": "2024-01-16",        // When claim was filed
  "description": "Vehicle collision...", // Incident details
  "status": "submitted",                // Status: submitted, approved, denied, under_investigation
  "priority": "normal",                 // Priority: normal, high, urgent
  "fraud_score": 0.15,                  // Decimal 0-1 (AI calculated)
  "created_at": "2024-01-16T10:00:00Z", // Timestamp
  "updated_at": "2024-01-16T10:00:00Z"  // Timestamp
}
```

### Indexes
- **Primary Key**: `claim_id` (hash)
- **GSI**: `status-index` (for filtering by status)

### Why This Structure?

**Denormalized Fields** (customer_name, email, phone):
- ✅ **Fast Display**: Show claim list without joining customers table
- ✅ **Audit Trail**: Preserve customer info at time of claim
- ✅ **Reduced Queries**: One query instead of two

**Fraud Score**:
- ✅ **AI Output**: Stored result from analyze_fraud_risk tool
- ✅ **Sorting**: Can sort claims by risk level
- ✅ **Filtering**: Find high-risk claims quickly

**Status Field**:
- ✅ **Workflow**: Track claim through processing stages
- ✅ **GSI**: Efficient queries like "all submitted claims"
- ✅ **Dashboard**: Count claims by status

### Access Patterns
1. Get claim by ID: `get_item(claim_id)`
2. List all claims: `scan()`
3. Filter by status: `query(status-index, status='submitted')`
4. Filter by fraud score: `scan(FilterExpression='fraud_score > 0.7')`
5. Get claims for policy: `scan(FilterExpression='policy_number = POL-123456')`

---

## 🗄️ Table 2: insurance-customers

### Purpose
Store customer master data and risk profiles.

### Schema
```json
{
  "customer_id": "CUST-001",            // Primary Key (String)
  "first_name": "John",                 // Customer first name
  "last_name": "Smith",                 // Customer last name
  "email": "john.smith@example.com",    // Contact email
  "phone": "+1-555-0101",               // Contact phone
  "address": "123 Main St...",          // Full address
  "date_of_birth": "1985-03-15",        // DOB for age verification
  "customer_since": "2020-01-10",       // Relationship start date
  "risk_profile": "low",                // Risk: low, medium, high
  "previous_claims_count": 1,           // Number - historical claims
  "created_at": "2024-01-01T00:00:00Z"  // Timestamp
}
```

### Indexes
- **Primary Key**: `customer_id` (hash)

### Why This Structure?

**Risk Profile**:
- ✅ **Fraud Detection**: High-risk customers trigger extra scrutiny
- ✅ **Pricing**: Can affect premium calculations
- ✅ **Pattern Analysis**: Track customer behavior over time

**Previous Claims Count**:
- ✅ **Fraud Indicator**: Frequent claimants are higher risk
- ✅ **Quick Check**: No need to count claims table
- ✅ **Updated**: Increment when claim is approved

**Separate from Claims**:
- ✅ **Privacy**: Customer PII in separate table
- ✅ **Updates**: Change address without touching claims
- ✅ **Reusability**: One customer, many claims/policies

### Access Patterns
1. Get customer by ID: `get_item(customer_id)`
2. Find by email: `scan(FilterExpression='email = ...')` (rare)
3. List high-risk customers: `scan(FilterExpression='risk_profile = high')`

---

## 🗄️ Table 3: insurance-policies

### Purpose
Store policy contracts and coverage details.

### Schema
```json
{
  "policy_number": "POL-123456",        // Primary Key (String)
  "customer_id": "CUST-001",            // Foreign Key to customers
  "policy_type": "auto",                // Type: auto, home, life, etc.
  "coverage_type": "comprehensive",     // Coverage level
  "policy_limit": 100000,               // Decimal - max coverage
  "deductible": 500,                    // Decimal - deductible amount
  "premium_amount": 1200,               // Decimal - annual premium
  "effective_date": "2024-01-01",       // Policy start date
  "expiration_date": "2025-01-01",      // Policy end date
  "status": "active",                   // Status: active, expired, cancelled
  "premium_current": true,              // Boolean - payments up to date
  "created_at": "2024-01-01T00:00:00Z"  // Timestamp
}
```

### Indexes
- **Primary Key**: `policy_number` (hash)

### Why This Structure?

**Policy Limit**:
- ✅ **Fraud Detection**: Claims exceeding limit are suspicious
- ✅ **Validation**: Check if claim amount is covered
- ✅ **Approval**: Auto-approve if within limit

**Premium Current**:
- ✅ **Fraud Indicator**: Delinquent accounts are higher risk
- ✅ **Validation**: Deny claims if premium not paid
- ✅ **Business Rule**: Policy must be current

**Separate from Customers**:
- ✅ **Multiple Policies**: One customer can have many policies
- ✅ **Policy Lifecycle**: Policies expire/renew independently
- ✅ **Coverage Changes**: Update policy without customer data

### Access Patterns
1. Get policy by number: `get_item(policy_number)`
2. Get policies for customer: `scan(FilterExpression='customer_id = CUST-001')`
3. Find expired policies: `scan(FilterExpression='status = expired')`

---

## 🔗 Data Relationships

```
Customer (CUST-001)
    ├── Policy (POL-123456)
    │   └── Claim (CLM-2024-001)
    │
    └── Policy (POL-789012)
        └── Claim (CLM-2024-002)
```

### Relationship Type: One-to-Many

**Customer → Policies**: One customer can have multiple policies
**Policy → Claims**: One policy can have multiple claims
**Customer → Claims**: One customer can have multiple claims

### Why Not Embedded?

**MongoDB Style (Embedded)**:
```json
{
  "customer": {
    "policies": [
      {
        "claims": [...]
      }
    ]
  }
}
```

**Problems**:
- ❌ Document size limits (400KB in DynamoDB)
- ❌ Update complexity (nested updates)
- ❌ Query inefficiency (scan entire document)
- ❌ Duplication (same policy in multiple claims)

**DynamoDB Style (Normalized)**:
```
customers table
policies table
claims table
```

**Benefits**:
- ✅ No size limits per entity
- ✅ Simple updates (one item)
- ✅ Efficient queries (direct access)
- ✅ No duplication

---

## 🎯 Sample Data Mapping

### CLM-2024-003 (High-Risk Case)

**Claims Table**:
```json
{
  "claim_id": "CLM-2024-003",
  "policy_number": "POL-345678",
  "customer_id": "CUST-003",
  "claim_amount": 85000.00,
  "fraud_score": 0.78,
  "status": "under_investigation"
}
```

**Customers Table**:
```json
{
  "customer_id": "CUST-003",
  "first_name": "Mike",
  "last_name": "Wilson",
  "risk_profile": "high",
  "previous_claims_count": 3
}
```

**Policies Table**:
```json
{
  "policy_number": "POL-345678",
  "customer_id": "CUST-003",
  "policy_limit": 50000,
  "premium_current": false
}
```

### Why High Risk?

**Fraud Indicators**:
1. ✅ Claim amount ($85K) > Policy limit ($50K)
2. ✅ Customer has 3 previous claims (high frequency)
3. ✅ Premium is delinquent (not current)
4. ✅ Customer risk profile is "high"

**Data Needed**:
- Claims table: claim_amount, fraud_score
- Customers table: previous_claims_count, risk_profile
- Policies table: policy_limit, premium_current

**Query Flow**:
1. Get claim from claims table
2. Get policy from policies table (check limit)
3. Get customer from customers table (check history)
4. Calculate fraud score based on all factors
5. Update claim with fraud_score and status

---

## 🔍 MCP Tool Data Access

### Tool 1: analyze_fraud_risk

**Data Needed**:
- Claim amount (claims table)
- Policy limit (policies table)
- Previous claims count (customers table)
- Premium status (policies table)

**Query Pattern**:
```python
claim = claims_table.get_item(Key={'claim_id': claim_id})
policy = policies_table.get_item(Key={'policy_number': claim['policy_number']})
customer = customers_table.get_item(Key={'customer_id': claim['customer_id']})

# Calculate fraud score
if claim['claim_amount'] > policy['policy_limit']:
    score += 0.3
if customer['previous_claims_count'] > 2:
    score += 0.2
if not policy['premium_current']:
    score += 0.2
```

### Tool 2: validate_policy_coverage

**Data Needed**:
- Policy status (policies table)
- Policy dates (policies table)
- Premium status (policies table)

**Query Pattern**:
```python
policy = policies_table.get_item(Key={'policy_number': policy_number})

valid = (
    policy['status'] == 'active' and
    policy['effective_date'] <= today <= policy['expiration_date'] and
    policy['premium_current'] == True
)
```

### Tool 3: get_claim_status

**Data Needed**:
- All claim fields (claims table)
- Customer name (denormalized in claims)
- Policy number (denormalized in claims)

**Query Pattern**:
```python
claim = claims_table.get_item(Key={'claim_id': claim_id})
# All data in one query - no joins needed!
```

### Tool 4: list_claims

**Data Needed**:
- All claims (claims table)
- Optional: filter by status (GSI)

**Query Pattern**:
```python
# All claims
claims = claims_table.scan()

# By status (efficient with GSI)
claims = claims_table.query(
    IndexName='status-index',
    KeyConditionExpression='status = :status'
)
```

---

## ✅ Data Validation Rules

### Claims Table
- `claim_id`: Required, unique, format CLM-YYYY-NNN
- `claim_amount`: Required, > 0, < 1000000
- `fraud_score`: Optional, 0.0 - 1.0
- `status`: Required, enum [submitted, approved, denied, under_investigation]

### Customers Table
- `customer_id`: Required, unique, format CUST-NNN
- `email`: Required, valid email format
- `risk_profile`: Required, enum [low, medium, high]
- `previous_claims_count`: Required, >= 0

### Policies Table
- `policy_number`: Required, unique, format POL-NNNNNN
- `policy_limit`: Required, > 0
- `premium_current`: Required, boolean
- `status`: Required, enum [active, expired, cancelled]

---

## 📈 Performance Considerations

### Read Patterns (90% of operations)
- Get claim by ID: **O(1)** - direct hash key access
- List claims by status: **O(n)** - GSI query (efficient)
- Get policy by number: **O(1)** - direct hash key access
- Get customer by ID: **O(1)** - direct hash key access

### Write Patterns (10% of operations)
- Create claim: **O(1)** - single put_item
- Update claim status: **O(1)** - single update_item
- Increment customer claims count: **O(1)** - atomic counter

### Optimization
- ✅ Denormalized customer name in claims (avoid joins)
- ✅ GSI on status for efficient filtering
- ✅ On-demand billing (scales automatically)
- ✅ No hot partitions (random claim IDs)

---

## 🎯 Summary

### Why This Design Works

1. **Normalized Structure**: Separate tables for each entity
2. **Strategic Denormalization**: Customer name in claims for display
3. **Efficient Indexes**: GSI on status for common queries
4. **Clear Relationships**: Foreign keys (policy_number, customer_id)
5. **Fraud Detection**: All data needed in 3 simple queries
6. **Scalability**: Each table scales independently
7. **Security**: Fine-grained IAM per table
8. **Performance**: O(1) access for most operations

### Data Flow Example

**User Query**: "Check fraud risk for CLM-2024-003"

1. Query claims table → Get claim details
2. Query policies table → Get policy limit
3. Query customers table → Get claim history
4. Calculate fraud score → 0.78 (HIGH)
5. Update claims table → Set fraud_score and status
6. Return result → "High risk, investigation needed"

**Total Queries**: 3 reads + 1 write = **4 DynamoDB operations**
**Total Time**: < 100ms

This design is **optimal for insurance claims processing**! ✅
