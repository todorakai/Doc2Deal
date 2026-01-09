"""
Demo data seeder for Doc2Deal
Run this script to populate the database with sample deals for demonstration.
"""
import asyncio
import sys
import os
from datetime import date, datetime, timedelta
from decimal import Decimal

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.supabase_client import get_supabase_client

# Sample deals data
DEMO_DEALS = [
    {
        "borrower_name": "ACME Corporation Limited",
        "facility_type": "Term Loan",
        "loan_amount": 50000000,
        "currency": "USD",
        "interest_rate": {
            "base_rate": "SOFR",
            "margin": 2.50,
            "all_in_rate": None,
            "floor": 1.00
        },
        "maturity_date": "2030-12-31",
        "signing_date": "2025-01-15",
        "availability_date": "2025-01-20",
        "covenants": [
            {
                "name": "Debt to Equity Ratio",
                "type": "financial",
                "description": "Total Debt to Total Equity shall not exceed 3.0:1.0",
                "threshold_value": 3.0,
                "threshold_operator": "lte",
                "test_frequency": "quarterly",
                "cure_period_days": 30
            },
            {
                "name": "Interest Coverage Ratio",
                "type": "financial",
                "description": "EBITDA to Interest Expense shall not be less than 3.5:1.0",
                "threshold_value": 3.5,
                "threshold_operator": "gte",
                "test_frequency": "quarterly",
                "cure_period_days": 30
            },
            {
                "name": "Current Ratio",
                "type": "financial",
                "description": "Current Assets to Current Liabilities shall not be less than 1.25:1.0",
                "threshold_value": 1.25,
                "threshold_operator": "gte",
                "test_frequency": "quarterly",
                "cure_period_days": 30
            },
            {
                "name": "Debt Service Coverage Ratio",
                "type": "financial",
                "description": "Cash Flow to Total Debt Service shall not be less than 1.20:1.0",
                "threshold_value": 1.20,
                "threshold_operator": "gte",
                "test_frequency": "quarterly",
                "cure_period_days": 30
            }
        ],
        "reporting_dates": [
            {"report_type": "Annual Financial Statements", "due_date": "2026-04-30", "frequency": "annually"},
            {"report_type": "Quarterly Financial Statements", "due_date": "2025-05-31", "frequency": "quarterly"},
            {"report_type": "Compliance Certificate", "due_date": "2025-05-31", "frequency": "quarterly"},
            {"report_type": "Annual Budget", "due_date": "2026-01-30", "frequency": "annually"}
        ]
    },
    {
        "borrower_name": "TechGlobal Industries Inc.",
        "facility_type": "Multicurrency Revolving Credit Facility",
        "loan_amount": 150000000,
        "currency": "EUR",
        "interest_rate": {
            "base_rate": "EURIBOR",
            "margin": 2.00,
            "all_in_rate": None,
            "floor": 0.50
        },
        "maturity_date": "2030-03-15",
        "signing_date": "2025-03-15",
        "availability_date": "2025-03-20",
        "covenants": [
            {
                "name": "Leverage Ratio",
                "type": "financial",
                "description": "Total Net Debt to EBITDA shall not exceed 3.50:1",
                "threshold_value": 3.50,
                "threshold_operator": "lte",
                "test_frequency": "quarterly",
                "cure_period_days": 20
            },
            {
                "name": "Interest Coverage Ratio",
                "type": "financial",
                "description": "EBITDA to Net Finance Charges shall not be less than 4.0:1",
                "threshold_value": 4.0,
                "threshold_operator": "gte",
                "test_frequency": "quarterly",
                "cure_period_days": 20
            },
            {
                "name": "Minimum Liquidity",
                "type": "financial",
                "description": "Maintain minimum liquidity of EUR 25,000,000",
                "threshold_value": 25000000,
                "threshold_operator": "gte",
                "test_frequency": "monthly",
                "cure_period_days": 10
            },
            {
                "name": "Capital Expenditure Limit",
                "type": "operational",
                "description": "Annual CapEx shall not exceed EUR 30,000,000",
                "threshold_value": 30000000,
                "threshold_operator": "lte",
                "test_frequency": "annually",
                "cure_period_days": 30
            },
            {
                "name": "Dividend Restriction",
                "type": "operational",
                "description": "No dividends if Leverage Ratio exceeds 2.5:1",
                "threshold_value": 2.5,
                "threshold_operator": "lte",
                "test_frequency": "quarterly",
                "cure_period_days": 0
            }
        ],
        "reporting_dates": [
            {"report_type": "Annual Audited Statements", "due_date": "2026-04-30", "frequency": "annually"},
            {"report_type": "Semi-Annual Statements", "due_date": "2025-08-31", "frequency": "semi-annually"},
            {"report_type": "Quarterly Management Accounts", "due_date": "2025-05-15", "frequency": "quarterly"},
            {"report_type": "Compliance Certificate", "due_date": "2025-05-15", "frequency": "quarterly"},
            {"report_type": "Annual Budget", "due_date": "2026-01-30", "frequency": "annually"}
        ]
    },
    {
        "borrower_name": "Skyline Properties LLC",
        "facility_type": "Senior Secured Term Loan",
        "loan_amount": 75000000,
        "currency": "GBP",
        "interest_rate": {
            "base_rate": "SONIA",
            "margin": 2.75,
            "all_in_rate": None,
            "floor": 0.00
        },
        "maturity_date": "2032-06-01",
        "signing_date": "2025-06-01",
        "availability_date": "2025-06-15",
        "covenants": [
            {
                "name": "Loan to Value Ratio",
                "type": "financial",
                "description": "Loan to Market Value shall not exceed 65%",
                "threshold_value": 65.0,
                "threshold_operator": "lte",
                "test_frequency": "semi-annually",
                "cure_period_days": 30
            },
            {
                "name": "Interest Coverage Ratio",
                "type": "financial",
                "description": "Net Rental Income to Debt Service shall not be less than 2.00:1",
                "threshold_value": 2.0,
                "threshold_operator": "gte",
                "test_frequency": "quarterly",
                "cure_period_days": 30
            },
            {
                "name": "Debt Service Coverage Ratio",
                "type": "financial",
                "description": "Net Operating Income to Total Debt Service shall not be less than 1.40:1",
                "threshold_value": 1.40,
                "threshold_operator": "gte",
                "test_frequency": "quarterly",
                "cure_period_days": 30
            },
            {
                "name": "Debt Yield",
                "type": "financial",
                "description": "Net Operating Income to Loan shall not be less than 8.0%",
                "threshold_value": 8.0,
                "threshold_operator": "gte",
                "test_frequency": "annually",
                "cure_period_days": 30
            },
            {
                "name": "Occupancy Covenant",
                "type": "operational",
                "description": "Minimum occupancy rate of 85% by lettable area",
                "threshold_value": 85.0,
                "threshold_operator": "gte",
                "test_frequency": "quarterly",
                "cure_period_days": 60
            },
            {
                "name": "Weighted Average Lease Term",
                "type": "operational",
                "description": "WALT shall not be less than 5 years",
                "threshold_value": 5.0,
                "threshold_operator": "gte",
                "test_frequency": "semi-annually",
                "cure_period_days": 90
            }
        ],
        "reporting_dates": [
            {"report_type": "Annual Audited Statements", "due_date": "2026-04-30", "frequency": "annually"},
            {"report_type": "Quarterly Financial Statements", "due_date": "2025-05-15", "frequency": "quarterly"},
            {"report_type": "Monthly Rent Roll", "due_date": "2025-02-15", "frequency": "monthly"},
            {"report_type": "Semi-Annual Valuation", "due_date": "2025-12-01", "frequency": "semi-annually"},
            {"report_type": "Quarterly Occupancy Report", "due_date": "2025-05-15", "frequency": "quarterly"},
            {"report_type": "Annual Property Budget", "due_date": "2025-12-01", "frequency": "annually"}
        ]
    },
    {
        "borrower_name": "Nordic Shipping AS",
        "facility_type": "Asset-Based Lending Facility",
        "loan_amount": 200000000,
        "currency": "USD",
        "interest_rate": {
            "base_rate": "SOFR",
            "margin": 3.25,
            "all_in_rate": None,
            "floor": 0.75
        },
        "maturity_date": "2029-09-30",
        "signing_date": "2024-09-30",
        "availability_date": "2024-10-15",
        "covenants": [
            {
                "name": "Loan to Value (Fleet)",
                "type": "financial",
                "description": "Loan to Fair Market Value of vessels shall not exceed 70%",
                "threshold_value": 70.0,
                "threshold_operator": "lte",
                "test_frequency": "semi-annually",
                "cure_period_days": 45
            },
            {
                "name": "Minimum Cash Balance",
                "type": "financial",
                "description": "Maintain minimum cash of USD 15,000,000",
                "threshold_value": 15000000,
                "threshold_operator": "gte",
                "test_frequency": "monthly",
                "cure_period_days": 15
            },
            {
                "name": "EBITDA Coverage",
                "type": "financial",
                "description": "EBITDA to Debt Service shall not be less than 1.25:1",
                "threshold_value": 1.25,
                "threshold_operator": "gte",
                "test_frequency": "quarterly",
                "cure_period_days": 30
            },
            {
                "name": "Working Capital",
                "type": "financial",
                "description": "Positive working capital at all times",
                "threshold_value": 0,
                "threshold_operator": "gte",
                "test_frequency": "quarterly",
                "cure_period_days": 30
            }
        ],
        "reporting_dates": [
            {"report_type": "Annual Financial Statements", "due_date": "2026-03-31", "frequency": "annually"},
            {"report_type": "Quarterly Statements", "due_date": "2025-05-15", "frequency": "quarterly"},
            {"report_type": "Fleet Valuation Report", "due_date": "2025-09-30", "frequency": "semi-annually"},
            {"report_type": "Vessel Earnings Report", "due_date": "2025-02-15", "frequency": "monthly"}
        ]
    },
    {
        "borrower_name": "MedTech Solutions GmbH",
        "facility_type": "Growth Capital Facility",
        "loan_amount": 35000000,
        "currency": "EUR",
        "interest_rate": {
            "base_rate": "EURIBOR",
            "margin": 4.50,
            "all_in_rate": None,
            "floor": 1.50
        },
        "maturity_date": "2028-12-31",
        "signing_date": "2025-01-01",
        "availability_date": "2025-01-15",
        "covenants": [
            {
                "name": "Revenue Growth",
                "type": "financial",
                "description": "Annual revenue growth shall not be less than 15%",
                "threshold_value": 15.0,
                "threshold_operator": "gte",
                "test_frequency": "annually",
                "cure_period_days": 60
            },
            {
                "name": "Gross Margin",
                "type": "financial",
                "description": "Gross margin shall not be less than 60%",
                "threshold_value": 60.0,
                "threshold_operator": "gte",
                "test_frequency": "quarterly",
                "cure_period_days": 30
            },
            {
                "name": "Cash Runway",
                "type": "financial",
                "description": "Maintain minimum 12 months cash runway",
                "threshold_value": 12.0,
                "threshold_operator": "gte",
                "test_frequency": "monthly",
                "cure_period_days": 30
            },
            {
                "name": "Customer Concentration",
                "type": "operational",
                "description": "No single customer shall exceed 25% of revenue",
                "threshold_value": 25.0,
                "threshold_operator": "lte",
                "test_frequency": "quarterly",
                "cure_period_days": 90
            }
        ],
        "reporting_dates": [
            {"report_type": "Annual Audited Statements", "due_date": "2026-03-31", "frequency": "annually"},
            {"report_type": "Quarterly Management Accounts", "due_date": "2025-05-15", "frequency": "quarterly"},
            {"report_type": "Monthly KPI Dashboard", "due_date": "2025-02-15", "frequency": "monthly"},
            {"report_type": "Board Meeting Minutes", "due_date": "2025-05-01", "frequency": "quarterly"}
        ]
    }
]


def seed_demo_data():
    """Seed the database with demo deals."""
    db = get_supabase_client()
    
    print("🌱 Seeding demo data...")
    
    for deal_data in DEMO_DEALS:
        print(f"  Creating deal: {deal_data['borrower_name']}")
        
        # Create document record
        doc_result = db.table("documents").insert({
            "filename": f"{deal_data['borrower_name'].replace(' ', '_')}_facility_agreement.pdf",
            "file_size": 1024000,
            "mime_type": "application/pdf",
            "raw_text": f"Sample loan agreement for {deal_data['borrower_name']}"
        }).execute()
        
        doc_id = doc_result.data[0]["id"]
        
        # Calculate next test dates
        today = date.today()
        next_quarter = today + timedelta(days=90)
        
        # Create deal
        deal_result = db.table("deals").insert({
            "document_id": doc_id,
            "borrower_name": deal_data["borrower_name"],
            "facility_type": deal_data["facility_type"],
            "loan_amount": deal_data["loan_amount"],
            "currency": deal_data["currency"],
            "interest_rate": deal_data["interest_rate"],
            "maturity_date": deal_data["maturity_date"],
            "signing_date": deal_data["signing_date"],
            "availability_date": deal_data["availability_date"],
            "ai_extracted": True,
            "status": "active"
        }).execute()
        
        deal_id = deal_result.data[0]["id"]
        
        # Create covenants
        for cov in deal_data["covenants"]:
            db.table("covenants").insert({
                "deal_id": deal_id,
                "name": cov["name"],
                "type": cov["type"],
                "description": cov["description"],
                "threshold_value": cov["threshold_value"],
                "threshold_operator": cov["threshold_operator"],
                "test_frequency": cov["test_frequency"],
                "next_test_date": next_quarter.isoformat(),
                "cure_period_days": cov["cure_period_days"]
            }).execute()
        
        # Create reporting dates
        for rep in deal_data["reporting_dates"]:
            db.table("reporting_dates").insert({
                "deal_id": deal_id,
                "report_type": rep["report_type"],
                "due_date": rep["due_date"],
                "frequency": rep["frequency"]
            }).execute()
    
    print(f"✅ Created {len(DEMO_DEALS)} demo deals")


def clear_demo_data():
    """Clear all data from the database."""
    db = get_supabase_client()
    
    print("🗑️  Clearing existing data...")
    
    # Delete in order due to foreign keys
    db.table("covenant_simulations").delete().neq("id", "00000000-0000-0000-0000-000000000000").execute()
    db.table("reporting_dates").delete().neq("id", "00000000-0000-0000-0000-000000000000").execute()
    db.table("covenants").delete().neq("id", "00000000-0000-0000-0000-000000000000").execute()
    db.table("deals").delete().neq("id", "00000000-0000-0000-0000-000000000000").execute()
    db.table("documents").delete().neq("id", "00000000-0000-0000-0000-000000000000").execute()
    
    print("✅ Data cleared")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Seed demo data for Doc2Deal")
    parser.add_argument("--clear", action="store_true", help="Clear existing data before seeding")
    parser.add_argument("--clear-only", action="store_true", help="Only clear data, don't seed")
    
    args = parser.parse_args()
    
    if args.clear or args.clear_only:
        clear_demo_data()
    
    if not args.clear_only:
        seed_demo_data()
    
    print("🎉 Done!")
