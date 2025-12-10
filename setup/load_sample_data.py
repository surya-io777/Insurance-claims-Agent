"""Load sample insurance claims data into DynamoDB tables"""
import boto3
import json
from datetime import datetime, timedelta
from decimal import Decimal
import os
from dotenv import load_dotenv

load_dotenv()

AWS_REGION = os.getenv('AWS_REGION', 'us-west-2')
dynamodb = boto3.resource('dynamodb', region_name=AWS_REGION)

def load_sample_claims():
    """Load sample claims data"""
    claims_table = dynamodb.Table('insurance-claims')
    
    sample_claims = [
        {
            "claim_id": "CLM-2024-001",
            "policy_number": "POL-123456",
            "customer_id": "CUST-001",
            "customer_name": "John Smith",
            "customer_email": "john.smith@example.com",
            "customer_phone": "+1-555-0101",
            "claim_type": "collision",
            "claim_amount": Decimal("15000.00"),
            "incident_date": "2024-01-15",
            "reported_date": "2024-01-16",
            "description": "Vehicle collision at intersection of Main St and Oak Ave. Airbags deployed, front-end damage to 2022 Honda Accord.",
            "status": "submitted",
            "priority": "normal",
            "fraud_score": Decimal("0.15"),
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        },
        {
            "claim_id": "CLM-2024-002",
            "policy_number": "POL-789012",
            "customer_id": "CUST-002",
            "customer_name": "Sarah Johnson",
            "customer_email": "sarah.j@example.com",
            "customer_phone": "+1-555-0102",
            "claim_type": "water_damage",
            "claim_amount": Decimal("75000.00"),
            "incident_date": "2024-02-01",
            "reported_date": "2024-02-01",
            "description": "Pipe burst in basement causing water damage to finished basement, flooring, and personal property.",
            "status": "approved",
            "priority": "high",
            "fraud_score": Decimal("0.08"),
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        },
        {
            "claim_id": "CLM-2024-003",
            "policy_number": "POL-345678",
            "customer_id": "CUST-003",
            "customer_name": "Mike Wilson",
            "customer_email": "m.wilson@example.com",
            "customer_phone": "+1-555-0103",
            "claim_type": "collision",
            "claim_amount": Decimal("85000.00"),
            "incident_date": "2024-02-10",
            "reported_date": "2024-02-12",
            "description": "Single vehicle accident on highway. Vehicle rolled over after swerving to avoid debris.",
            "status": "under_investigation",
            "priority": "urgent",
            "fraud_score": Decimal("0.78"),
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        },
        {
            "claim_id": "CLM-2024-004",
            "policy_number": "POL-901234",
            "customer_id": "CUST-004",
            "customer_name": "Lisa Davis",
            "customer_email": "lisa.davis@example.com",
            "customer_phone": "+1-555-0104",
            "claim_type": "theft",
            "claim_amount": Decimal("25000.00"),
            "incident_date": "2024-02-15",
            "reported_date": "2024-02-15",
            "description": "Burglary occurred while on vacation. Electronics, jewelry, and cash stolen from master bedroom.",
            "status": "submitted",
            "priority": "high",
            "fraud_score": Decimal("0.22"),
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        },
        {
            "claim_id": "CLM-2024-005",
            "policy_number": "POL-567890",
            "customer_id": "CUST-005",
            "customer_name": "Robert Chen",
            "customer_email": "r.chen@example.com",
            "customer_phone": "+1-555-0105",
            "claim_type": "comprehensive",
            "claim_amount": Decimal("45000.00"),
            "incident_date": "2024-02-20",
            "reported_date": "2024-02-21",
            "description": "Hail damage to vehicle during severe storm. Multiple dents on hood, roof, and trunk.",
            "status": "approved",
            "priority": "normal",
            "fraud_score": Decimal("0.12"),
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
    ]
    
    for claim in sample_claims:
        claims_table.put_item(Item=claim)
        print(f"✓ Loaded claim: {claim['claim_id']}")

def load_sample_customers():
    """Load sample customer data"""
    customers_table = dynamodb.Table('insurance-customers')
    
    sample_customers = [
        {
            "customer_id": "CUST-001",
            "first_name": "John",
            "last_name": "Smith",
            "email": "john.smith@example.com",
            "phone": "+1-555-0101",
            "address": "123 Main St, Springfield, IL 62701",
            "date_of_birth": "1985-03-15",
            "customer_since": "2020-01-10",
            "risk_profile": "low",
            "previous_claims_count": 1,
            "created_at": datetime.now().isoformat()
        },
        {
            "customer_id": "CUST-002",
            "first_name": "Sarah",
            "last_name": "Johnson",
            "email": "sarah.j@example.com",
            "phone": "+1-555-0102",
            "address": "456 Oak Street, Springfield, IL 62702",
            "date_of_birth": "1990-07-22",
            "customer_since": "2019-05-15",
            "risk_profile": "low",
            "previous_claims_count": 0,
            "created_at": datetime.now().isoformat()
        },
        {
            "customer_id": "CUST-003",
            "first_name": "Mike",
            "last_name": "Wilson",
            "email": "m.wilson@example.com",
            "phone": "+1-555-0103",
            "address": "789 Elm Ave, Springfield, IL 62703",
            "date_of_birth": "1978-11-30",
            "customer_since": "2021-03-20",
            "risk_profile": "high",
            "previous_claims_count": 3,
            "created_at": datetime.now().isoformat()
        },
        {
            "customer_id": "CUST-004",
            "first_name": "Lisa",
            "last_name": "Davis",
            "email": "lisa.davis@example.com",
            "phone": "+1-555-0104",
            "address": "321 Pine Road, Springfield, IL 62704",
            "date_of_birth": "1988-05-18",
            "customer_since": "2018-09-10",
            "risk_profile": "low",
            "previous_claims_count": 0,
            "created_at": datetime.now().isoformat()
        },
        {
            "customer_id": "CUST-005",
            "first_name": "Robert",
            "last_name": "Chen",
            "email": "r.chen@example.com",
            "phone": "+1-555-0105",
            "address": "654 Maple Dr, Springfield, IL 62705",
            "date_of_birth": "1992-09-25",
            "customer_since": "2020-11-05",
            "risk_profile": "low",
            "previous_claims_count": 1,
            "created_at": datetime.now().isoformat()
        }
    ]
    
    for customer in sample_customers:
        customers_table.put_item(Item=customer)
        print(f"✓ Loaded customer: {customer['customer_id']}")

def load_sample_policies():
    """Load sample policy data"""
    policies_table = dynamodb.Table('insurance-policies')
    
    sample_policies = [
        {
            "policy_number": "POL-123456",
            "customer_id": "CUST-001",
            "policy_type": "auto",
            "coverage_type": "comprehensive",
            "policy_limit": Decimal("100000"),
            "deductible": Decimal("500"),
            "premium_amount": Decimal("1200"),
            "effective_date": "2024-01-01",
            "expiration_date": "2025-01-01",
            "status": "active",
            "premium_current": True,
            "created_at": datetime.now().isoformat()
        },
        {
            "policy_number": "POL-789012",
            "customer_id": "CUST-002",
            "policy_type": "home",
            "coverage_type": "dwelling",
            "policy_limit": Decimal("250000"),
            "deductible": Decimal("1000"),
            "premium_amount": Decimal("1800"),
            "effective_date": "2024-01-01",
            "expiration_date": "2025-01-01",
            "status": "active",
            "premium_current": True,
            "created_at": datetime.now().isoformat()
        },
        {
            "policy_number": "POL-345678",
            "customer_id": "CUST-003",
            "policy_type": "auto",
            "coverage_type": "collision",
            "policy_limit": Decimal("50000"),
            "deductible": Decimal("1000"),
            "premium_amount": Decimal("1500"),
            "effective_date": "2024-01-01",
            "expiration_date": "2025-01-01",
            "status": "active",
            "premium_current": False,
            "created_at": datetime.now().isoformat()
        },
        {
            "policy_number": "POL-901234",
            "customer_id": "CUST-004",
            "policy_type": "home",
            "coverage_type": "personal_property",
            "policy_limit": Decimal("150000"),
            "deductible": Decimal("500"),
            "premium_amount": Decimal("1400"),
            "effective_date": "2024-01-01",
            "expiration_date": "2025-01-01",
            "status": "active",
            "premium_current": True,
            "created_at": datetime.now().isoformat()
        },
        {
            "policy_number": "POL-567890",
            "customer_id": "CUST-005",
            "policy_type": "auto",
            "coverage_type": "comprehensive",
            "policy_limit": Decimal("75000"),
            "deductible": Decimal("250"),
            "premium_amount": Decimal("1100"),
            "effective_date": "2024-01-01",
            "expiration_date": "2025-01-01",
            "status": "active",
            "premium_current": True,
            "created_at": datetime.now().isoformat()
        }
    ]
    
    for policy in sample_policies:
        policies_table.put_item(Item=policy)
        print(f"✓ Loaded policy: {policy['policy_number']}")

if __name__ == "__main__":
    print("🔄 Loading sample data into DynamoDB...")
    print()
    
    print("📋 Loading claims...")
    load_sample_claims()
    print()
    
    print("👥 Loading customers...")
    load_sample_customers()
    print()
    
    print("📄 Loading policies...")
    load_sample_policies()
    print()
    
    print("✅ Sample data loaded successfully!")
    print()
    print("Summary:")
    print("  - 5 claims loaded")
    print("  - 5 customers loaded")
    print("  - 5 policies loaded")
