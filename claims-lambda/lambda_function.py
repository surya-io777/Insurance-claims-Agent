"""Insurance Claims Lambda Function - MCP Tools"""
import json
import boto3
import logging
from decimal import Decimal
from boto3.dynamodb.conditions import Key

logger = logging.getLogger()
logger.setLevel(logging.INFO)

dynamodb = boto3.resource('dynamodb', region_name='us-east-1')

CLAIMS_TABLE = 'bedrock-insurance-claims-dev-claims'
CUSTOMERS_TABLE = 'bedrock-insurance-claims-dev-customers'
POLICIES_TABLE = 'bedrock-insurance-claims-dev-policies'
FRAUD_PATTERNS_TABLE = 'bedrock-insurance-claims-dev-fraud-patterns'

class DecimalEncoder(json.JSONEncoder):
    def default(self, o):
        if isinstance(o, Decimal):
            return float(o)
        return super().default(o)

def tool_analyze_fraud_risk(claim_data):
    """Analyze claim for fraud indicators"""
    try:
        claim_amount = claim_data.get('claim_amount', 0)
        description = claim_data.get('description', '').lower()
        
        fraud_score = 0.0
        indicators = []
        
        if claim_amount > 100000:
            indicators.append("high_amount")
            fraud_score += 0.3
        elif claim_amount > 50000:
            indicators.append("elevated_amount")
            fraud_score += 0.2
        
        suspicious_keywords = ['total loss', 'stolen', 'fire']
        for keyword in suspicious_keywords:
            if keyword in description:
                indicators.append(f"keyword_{keyword.replace(' ', '_')}")
                fraud_score += 0.1
        
        fraud_score = min(1.0, fraud_score)
        risk_level = "high" if fraud_score >= 0.7 else "medium" if fraud_score >= 0.4 else "low"
        
        return {
            "fraud_score": fraud_score,
            "risk_level": risk_level,
            "fraud_indicators": indicators,
            "recommendation": "investigate" if fraud_score > 0.5 else "approve"
        }
    except Exception as e:
        return {"error": str(e)}

def tool_validate_policy_coverage(claim_data):
    """Validate policy coverage"""
    try:
        table = dynamodb.Table(POLICIES_TABLE)
        policy_number = claim_data.get('policy_number')
        
        response = table.get_item(Key={'policy_number': policy_number})
        policy = response.get('Item')
        
        if not policy:
            return {"policy_valid": False, "issues": ["policy_not_found"]}
        
        claim_amount = claim_data.get('claim_amount', 0)
        claim_type = claim_data.get('claim_type', '')
        
        coverage_limits = policy.get('coverage_limits', {})
        coverage_amount = coverage_limits.get(claim_type, 0)
        
        issues = []
        if policy.get('status') != 'active':
            issues.append("policy_inactive")
        if coverage_amount == 0:
            issues.append("coverage_not_included")
        elif claim_amount > coverage_amount:
            issues.append("exceeds_coverage_limit")
        
        return {
            "policy_valid": len(issues) == 0,
            "issues": issues,
            "coverage_amount": float(coverage_amount),
            "recommendation": "deny" if issues else "approve"
        }
    except Exception as e:
        return {"error": str(e)}

def tool_get_claim_status(claim_id):
    """Get claim status"""
    try:
        table = dynamodb.Table(CLAIMS_TABLE)
        response = table.get_item(Key={'claim_id': claim_id})
        return response.get('Item', {"error": "Claim not found"})
    except Exception as e:
        return {"error": str(e)}

def tool_list_claims(limit=25):
    """List claims"""
    try:
        table = dynamodb.Table(CLAIMS_TABLE)
        response = table.scan(Limit=limit)
        return response.get('Items', [])
    except Exception as e:
        return {"error": str(e)}

def lambda_handler(event, context):
    """Lambda handler"""
    try:
        logger.info(f"Event: {json.dumps(event)}")
        
        action_name = event['action_name']
        result = None
        
        if action_name == 'analyze_fraud_risk':
            result = tool_analyze_fraud_risk(event.get('claim_data', {}))
        elif action_name == 'validate_policy_coverage':
            result = tool_validate_policy_coverage(event.get('claim_data', {}))
        elif action_name == 'get_claim_status':
            result = tool_get_claim_status(event['claim_id'])
        elif action_name == 'list_claims':
            result = tool_list_claims(event.get('limit', 25))
        else:
            return {
                'statusCode': 400,
                'body': json.dumps({'error': f"Unknown action: {action_name}"})
            }
        
        return {
            'statusCode': 200,
            'body': json.dumps(result, cls=DecimalEncoder)
        }
    
    except Exception as e:
        logger.error(f"Error: {e}")
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }