
import random
import time
import uuid

ISSUES = [
    {
        "type": "CHECKOUT_BROKEN",
        "description": "Customer unable to complete purchase. 500 Error at /api/v3/checkout.",
        "severity": "CRITICAL",
        "pattern": "payment_gateway_timeout"
    },
    {
        "type": "WEBHOOK_MISSING",
        "description": "Order created in Shopify but not syncing to ERP.",
        "severity": "HIGH",
        "pattern": "webhook_delivery_failure"
    },
    {
        "type": "API_MISMATCH",
        "description": "Frontend returning undefined for product.price using legacy query.",
        "severity": "MEDIUM",
        "pattern": "graphql_schema_error"
    },
    {
        "type": "INVENTORY_SYNC_FAIL",
        "description": "Stock level shows 0 on storefront but 50 in WMS.",
        "severity": "MEDIUM",
        "pattern": "race_condition_inventory"
    },
    {
        "type": "MIGRATION_STAGE_ERROR",
        "description": "Merchant stuck in 'Data Migration' state for > 6 hours.",
        "severity": "HIGH",
        "pattern": "job_hung_process"
    }
]

DATA_STAGES = ["PRE_MIGRATION", "DATA_MIGRATION_IN_PROGRESS", "HEADLESS_MIGRATED", "POST_LAUNCH_STABILIZATION"]

def generate_mock_ticket():
    """Generates a random support ticket dictionary"""
    issue = random.choice(ISSUES)
    merchant_id = f"MCH-{random.randint(1000, 9999)}"
    
    return {
        "ticket_id": f"TKT-{random.randint(10000, 99999)}",
        "merchant_id": merchant_id,
        "issue_type": issue["type"],
        "description": issue["description"],
        "migration_stage": random.choice(DATA_STAGES),
        "error_pattern": issue["pattern"],
        "severity": issue["severity"],
        "timestamp": time.time(),
        "affected_count": random.randint(1, 150) # Randomize impact
    }
