# Sample Insurance Claims Data

## Overview

This document describes the sample data included for testing the insurance claims processing system. The data is based on realistic insurance scenarios from the reference implementation.

## Data Structure

### Claims (5 samples)

| Claim ID | Policy | Customer | Type | Amount | Status | Fraud Score |
|----------|--------|----------|------|--------|--------|-------------|
| CLM-2024-001 | POL-123456 | John Smith | Collision | $15,000 | Submitted | 0.15 (Low) |
| CLM-2024-002 | POL-789012 | Sarah Johnson | Water Damage | $75,000 | Approved | 0.08 (Low) |
| CLM-2024-003 | POL-345678 | Mike Wilson | Collision | $85,000 | Under Investigation | 0.78 (High) |
| CLM-2024-004 | POL-901234 | Lisa Davis | Theft | $25,000 | Submitted | 0.22 (Low) |
| CLM-2024-005 | POL-567890 | Robert Chen | Comprehensive | $45,000 | Approved | 0.12 (Low) |

### Customers (5 samples)

| Customer ID | Name | Email | Phone | Risk Profile | Previous Claims |
|-------------|------|-------|-------|--------------|-----------------|
| CUST-001 | John Smith | john.smith@example.com | +1-555-0101 | Low | 1 |
| CUST-002 | Sarah Johnson | sarah.j@example.com | +1-555-0102 | Low | 0 |
| CUST-003 | Mike Wilson | m.wilson@example.com | +1-555-0103 | High | 3 |
| CUST-004 | Lisa Davis | lisa.davis@example.com | +1-555-0104 | Low | 0 |
| CUST-005 | Robert Chen | r.chen@example.com | +1-555-0105 | Low | 1 |

### Policies (5 samples)

| Policy Number | Customer | Type | Coverage | Limit | Deductible | Premium | Status |
|---------------|----------|------|----------|-------|------------|---------|--------|
| POL-123456 | CUST-001 | Auto | Comprehensive | $100,000 | $500 | $1,200/yr | Active |
| POL-789012 | CUST-002 | Home | Dwelling | $250,000 | $1,000 | $1,800/yr | Active |
| POL-345678 | CUST-003 | Auto | Collision | $50,000 | $1,000 | $1,500/yr | Active (Delinquent) |
| POL-901234 | CUST-004 | Home | Personal Property | $150,000 | $500 | $1,400/yr | Active |
| POL-567890 | CUST-005 | Auto | Comprehensive | $75,000 | $250 | $1,100/yr | Active |

## Detailed Claim Scenarios

### CLM-2024-001: Standard Auto Collision (Low Risk)
- **Scenario**: Intersection collision with airbag deployment
- **Amount**: $15,000
- **Indicators**: Police report filed, witnesses present, clean history
- **Expected Outcome**: Standard processing, likely approval
- **Fraud Score**: 0.15 (Low)

### CLM-2024-002: Home Water Damage (Low Risk)
- **Scenario**: Frozen pipe burst in basement
- **Amount**: $75,000
- **Indicators**: Immediate reporting, emergency services called, photos available
- **Expected Outcome**: Fast-track approval
- **Fraud Score**: 0.08 (Very Low)

### CLM-2024-003: Highway Rollover (High Risk) ⚠️
- **Scenario**: Single vehicle rollover on highway
- **Amount**: $85,000 (exceeds policy limit of $50,000)
- **Indicators**: 
  - Delayed reporting (2 days)
  - Amount exceeds policy limit
  - 3 previous claims
  - Premium delinquent
- **Expected Outcome**: Detailed investigation required
- **Fraud Score**: 0.78 (High)

### CLM-2024-004: Home Burglary (Low Risk)
- **Scenario**: Burglary while on vacation
- **Amount**: $25,000
- **Indicators**: Police report, forced entry, neighbor witness
- **Expected Outcome**: Standard investigation, likely approval
- **Fraud Score**: 0.22 (Low)

### CLM-2024-005: Hail Damage (Low Risk)
- **Scenario**: Vehicle hail damage during storm
- **Amount**: $45,000
- **Indicators**: Weather service report, multiple claims in area, photos
- **Expected Outcome**: Fast-track approval (weather event)
- **Fraud Score**: 0.12 (Very Low)

## Fraud Patterns Reference

Based on the reference data, here are common fraud indicators:

### FP-001: Amount Near Policy Limit
- **Risk Score**: 0.7
- **Indicators**: 
  - Claim amount > 90% of policy limit
  - Round number amounts
  - Lack of documentation
- **Example**: CLM-2024-003 ($85K claim on $50K policy)

### FP-002: Delayed Reporting
- **Risk Score**: 0.6
- **Indicators**:
  - Reporting delay > 7 days
  - Vague incident details
  - No police report
- **Example**: CLM-2024-003 (2-day delay)

### FP-003: Frequent Claimant
- **Risk Score**: 0.8
- **Indicators**:
  - More than 2 claims in 12 months
  - Different policy types
  - Increasing claim amounts
- **Example**: Mike Wilson (CUST-003) with 3 previous claims

### FP-004: Weather Event Opportunist
- **Risk Score**: 0.5
- **Indicators**:
  - Reported within 24 hours of weather event
  - No prior maintenance records
  - Claim exceeds typical damage
- **Note**: CLM-2024-005 is legitimate (has weather service report)

### FP-005: Documentation Anomalies
- **Risk Score**: 0.9
- **Indicators**:
  - Receipts from same vendor
  - Photocopied receipts only
  - Inconsistent damage descriptions

## Loading Sample Data

### Method 1: Python Script
```bash
cd setup
python load_sample_data.py
```

### Method 2: Manual DynamoDB Console
1. Open DynamoDB console
2. Select each table (claims, customers, policies)
3. Use "Create item" to add records manually
4. Copy data from JSON format below

### JSON Format

#### Claims Table
```json
{
  "claim_id": "CLM-2024-001",
  "policy_number": "POL-123456",
  "customer_id": "CUST-001",
  "customer_name": "John Smith",
  "claim_amount": 15000.00,
  "claim_type": "collision",
  "status": "submitted",
  "fraud_score": 0.15
}
```

#### Customers Table
```json
{
  "customer_id": "CUST-001",
  "first_name": "John",
  "last_name": "Smith",
  "email": "john.smith@example.com",
  "risk_profile": "low",
  "previous_claims_count": 1
}
```

#### Policies Table
```json
{
  "policy_number": "POL-123456",
  "customer_id": "CUST-001",
  "policy_type": "auto",
  "policy_limit": 100000,
  "status": "active",
  "premium_current": true
}
```

## Testing Scenarios

### Scenario 1: Low-Risk Claim Processing
```
Query: "Check fraud risk for claim CLM-2024-001"
Expected: Low fraud score (0.15), recommend standard processing
```

### Scenario 2: High-Risk Investigation
```
Query: "Analyze claim CLM-2024-003 for fraud indicators"
Expected: High fraud score (0.78), recommend detailed investigation
Reasons: Amount exceeds limit, delayed reporting, frequent claimant
```

### Scenario 3: Policy Validation
```
Query: "Validate policy POL-345678 for claim CLM-2024-003"
Expected: Policy active but premium delinquent, coverage concerns
```

### Scenario 4: Customer History Review
```
Query: "Show claim history for customer CUST-003"
Expected: High-risk profile, 3 previous claims, pattern analysis
```

### Scenario 5: Batch Claims Review
```
Query: "List all pending claims with high fraud scores"
Expected: CLM-2024-003 (0.78 score, under investigation)
```

## Data Relationships

```
Customer (CUST-001)
    ├── Policy (POL-123456)
    │   └── Claim (CLM-2024-001)
    │
Customer (CUST-002)
    ├── Policy (POL-789012)
    │   └── Claim (CLM-2024-002)
    │
Customer (CUST-003) [HIGH RISK]
    ├── Policy (POL-345678) [DELINQUENT]
    │   └── Claim (CLM-2024-003) [HIGH FRAUD SCORE]
    │
Customer (CUST-004)
    ├── Policy (POL-901234)
    │   └── Claim (CLM-2024-004)
    │
Customer (CUST-005)
    ├── Policy (POL-567890)
    │   └── Claim (CLM-2024-005)
```

## Frontend Testing

### Login to Claimant Portal
1. Navigate to frontend
2. Enter policy number: `POL-123456`
3. View policy details for John Smith
4. Submit new claim

### Adjuster Dashboard
1. View all 5 claims in queue
2. Sort by fraud score (CLM-2024-003 at top)
3. Click "Review" on high-risk claim
4. See AI recommendations

### Chat Interface
```
Agent: "Show me all claims for policy POL-123456"
Response: CLM-2024-001 details

Agent: "Which claims need urgent attention?"
Response: CLM-2024-003 (high fraud score, exceeds limit)

Agent: "Validate coverage for claim CLM-2024-002"
Response: Policy POL-789012 active, $250K limit, claim within coverage
```

## Extending Sample Data

To add more claims:

```python
new_claim = {
    "claim_id": "CLM-2024-006",
    "policy_number": "POL-XXXXXX",
    "customer_id": "CUST-XXX",
    "claim_amount": Decimal("XXXXX.XX"),
    "claim_type": "collision|theft|water_damage|fire|etc",
    "status": "submitted|approved|denied|under_investigation",
    "fraud_score": Decimal("0.XX"),
    "created_at": datetime.now().isoformat()
}
```

## Data Cleanup

To remove all sample data:

```bash
# Delete all items from tables
aws dynamodb scan --table-name insurance-claims --attributes-to-get claim_id --output json | \
jq -r '.Items[].claim_id.S' | \
xargs -I {} aws dynamodb delete-item --table-name insurance-claims --key '{"claim_id":{"S":"{}"}}'
```

Or use the Python script:
```python
# Clear all tables
claims_table.scan()['Items'].forEach(item => claims_table.delete_item(Key={'claim_id': item['claim_id']}))
```

## Summary

- **5 realistic claims** covering various scenarios
- **1 high-risk case** (CLM-2024-003) for fraud detection testing
- **Complete relationships** between customers, policies, and claims
- **Fraud patterns** based on industry standards
- **Ready to test** all MCP tools and frontend features

Use this data to demonstrate the full capabilities of the insurance claims processing system!
