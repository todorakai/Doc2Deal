"""Cerebras AI client with load balancing for loan document extraction."""
import json
import re
from datetime import date
from decimal import Decimal
from typing import List, Optional, Any
from dataclasses import dataclass, field
from cerebras.cloud.sdk import Cerebras
from config import get_settings


@dataclass
class ExtractionResult:
    """Result of AI-powered document extraction."""
    loan_amount: Optional[Decimal] = None
    currency: str = "USD"
    borrower_name: str = ""
    facility_type: Optional[str] = None
    interest_rate: dict = field(default_factory=lambda: {
        "base_rate": "SOFR",
        "margin": 0.0,
        "all_in_rate": None,
        "floor": None
    })
    maturity_date: Optional[str] = None
    signing_date: Optional[str] = None
    availability_date: Optional[str] = None
    covenants: List[dict] = field(default_factory=list)
    reporting_dates: List[dict] = field(default_factory=list)
    raw_response: str = ""
    ai_extracted: bool = True


class CerebrasClient:
    """
    Cerebras AI client with round-robin load balancing across API keys.
    """
    
    EXTRACTION_PROMPT = """You are an expert loan document analyst. Extract structured data from the following loan agreement text.

Return a JSON object with these fields:
{
    "borrower_name": "Name of the borrower/obligor",
    "facility_type": "Type of facility (Term Loan, Revolving Credit, etc.)",
    "loan_amount": 0.00,
    "currency": "USD",
    "interest_rate": {
        "base_rate": "SOFR or LIBOR or other",
        "margin": 0.00,
        "all_in_rate": null,
        "floor": null
    },
    "maturity_date": "YYYY-MM-DD or null",
    "signing_date": "YYYY-MM-DD or null", 
    "availability_date": "YYYY-MM-DD or null",
    "covenants": [
        {
            "name": "Covenant name",
            "type": "financial|operational|reporting",
            "description": "Description",
            "threshold_value": 0.00,
            "threshold_operator": "gte|lte|eq|between",
            "threshold_max": null,
            "test_frequency": "quarterly|annually|monthly|semi-annually",
            "cure_period_days": 30
        }
    ],
    "reporting_dates": [
        {
            "report_type": "Type of report",
            "due_date": "YYYY-MM-DD",
            "frequency": "quarterly|annually|monthly",
            "description": "Description"
        }
    ]
}

Important:
- Extract ALL financial covenants (debt ratios, coverage ratios, etc.)
- Extract ALL reporting requirements and deadlines
- Use null for fields that cannot be determined
- Amounts should be numbers without currency symbols
- Dates should be in YYYY-MM-DD format

LOAN DOCUMENT TEXT:
"""

    def __init__(self, api_keys: Optional[List[str]] = None):
        """
        Initialize Cerebras client with API keys for load balancing.
        
        Args:
            api_keys: List of API keys. If None, loads from settings.
        """
        settings = get_settings()
        self.api_keys = api_keys or settings.cerebras_keys_list
        self.model = settings.cerebras_model
        self.max_tokens = settings.cerebras_max_tokens
        self.current_key_index = 0
        self._request_count = 0
        self._key_usage: dict[str, int] = {k: 0 for k in self.api_keys}
    
    def _get_next_key(self) -> str:
        """
        Get next API key using round-robin load balancing.
        
        Returns:
            Next API key in rotation
        """
        if not self.api_keys:
            raise ValueError("No Cerebras API keys configured")
        
        key = self.api_keys[self.current_key_index]
        self._key_usage[key] = self._key_usage.get(key, 0) + 1
        self.current_key_index = (self.current_key_index + 1) % len(self.api_keys)
        self._request_count += 1
        return key
    
    def get_key_usage_stats(self) -> dict[str, int]:
        """Get usage statistics for each API key."""
        return self._key_usage.copy()
    
    async def extract_deal_data(self, document_text: str) -> ExtractionResult:
        """
        Use LLM to extract structured deal data from document text.
        
        Args:
            document_text: Raw text extracted from loan document
            
        Returns:
            ExtractionResult with parsed deal data
        """
        api_key = self._get_next_key()
        
        try:
            client = Cerebras(api_key=api_key)
            
            # Truncate text if too long (keep first ~100k chars)
            max_text_length = 100000
            if len(document_text) > max_text_length:
                document_text = document_text[:max_text_length] + "\n\n[Document truncated...]"
            
            response = client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert loan document analyst. Always respond with valid JSON only."
                    },
                    {
                        "role": "user", 
                        "content": self.EXTRACTION_PROMPT + document_text
                    }
                ],
                model=self.model,
                stream=False,
                max_completion_tokens=self.max_tokens,
                temperature=0.3,  # Lower temperature for more consistent extraction
                top_p=0.95
            )
            
            raw_response = response.choices[0].message.content
            return self._parse_response(raw_response)
            
        except Exception as e:
            # Return empty result on failure - caller should fall back to rule-based
            return ExtractionResult(
                raw_response=str(e),
                ai_extracted=False
            )
    
    def _parse_response(self, raw_response: str) -> ExtractionResult:
        """Parse LLM response into ExtractionResult."""
        try:
            # Try to extract JSON from response
            json_match = re.search(r'\{[\s\S]*\}', raw_response)
            if not json_match:
                return ExtractionResult(raw_response=raw_response, ai_extracted=False)
            
            data = json.loads(json_match.group())
            
            # Parse interest rate
            ir_data = data.get("interest_rate", {})
            interest_rate = {
                "base_rate": ir_data.get("base_rate", "SOFR"),
                "margin": float(ir_data.get("margin", 0) or 0),
                "all_in_rate": float(ir_data["all_in_rate"]) if ir_data.get("all_in_rate") else None,
                "floor": float(ir_data["floor"]) if ir_data.get("floor") else None,
            }
            
            # Parse loan amount
            loan_amount = None
            if data.get("loan_amount"):
                try:
                    loan_amount = Decimal(str(data["loan_amount"]))
                except:
                    pass
            
            return ExtractionResult(
                loan_amount=loan_amount,
                currency=data.get("currency", "USD"),
                borrower_name=data.get("borrower_name", ""),
                facility_type=data.get("facility_type"),
                interest_rate=interest_rate,
                maturity_date=data.get("maturity_date"),
                signing_date=data.get("signing_date"),
                availability_date=data.get("availability_date"),
                covenants=data.get("covenants", []),
                reporting_dates=data.get("reporting_dates", []),
                raw_response=raw_response,
                ai_extracted=True
            )
            
        except json.JSONDecodeError:
            return ExtractionResult(raw_response=raw_response, ai_extracted=False)


class RuleBasedExtractor:
    """Fallback rule-based extraction using regex patterns."""
    
    # Common patterns in loan documents
    AMOUNT_PATTERNS = [
        r'(?:USD|EUR|GBP|\$|€|£)\s*([\d,]+(?:\.\d{2})?)\s*(?:million|mn|m)?',
        r'([\d,]+(?:\.\d{2})?)\s*(?:USD|EUR|GBP)',  # Amount before currency
        r'Facility Amount[:\s]+(?:USD|EUR|GBP|\$|€|£)?\s*([\d,]+(?:\.\d{2})?)',
    ]
    DATE_PATTERN = r'(\d{1,2}[-/]\d{1,2}[-/]\d{2,4}|\d{4}[-/]\d{1,2}[-/]\d{1,2}|\d{1,2}\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4})'
    RATE_PATTERNS = [
        r'(?:SOFR|SONIA|LIBOR|EURIBOR)\s*(?:\+|plus)\s*([\d.]+)\s*(?:%|percent)?',
        r'Interest Rate[:\s]+(?:SOFR|SONIA|LIBOR|EURIBOR)\s*\+\s*([\d.]+)%?',
    ]
    BORROWER_PATTERNS = [
        r'(?:Borrower|Obligor)[:\s]+([A-Z][A-Za-z\s,\.]+(?:Inc|LLC|Ltd|Corp|Limited|PLC|LP))',
        r'([A-Z][A-Z\s]+(?:LLC|INC|LTD|CORP|LIMITED|PLC|LP))\s*(?:\n|,)?\s*as\s+Borrower',
        r'([A-Z][A-Za-z\s]+(?:LLC|Inc|Ltd|Corp|Limited|PLC|LP))\s*\("Borrower"\)',
    ]
    
    COVENANT_PATTERNS = {
        "Debt to Equity": r'(?:debt[- ]to[- ]equity|leverage)\s*(?:ratio)?\s*(?:of|:)?\s*(?:not\s+(?:more|greater)\s+than|<=?|≤)\s*([\d.]+)',
        "Interest Coverage": r'(?:interest\s+coverage)\s*(?:ratio)?\s*(?:of|:)?\s*(?:not\s+less\s+than|>=?|≥)\s*([\d.]+)',
        "Current Ratio": r'(?:current\s+ratio)\s*(?:of|:)?\s*(?:not\s+less\s+than|>=?|≥)\s*([\d.]+)',
        "Debt Service Coverage": r'(?:debt\s+service\s+coverage|DSCR)\s*(?:ratio)?\s*(?:of|:)?\s*(?:not\s+less\s+than|>=?|≥)\s*([\d.]+)',
        "Loan to Value": r'(?:loan[- ]to[- ]value|LTV)\s*(?:ratio)?\s*(?:shall\s+not\s+exceed|not\s+(?:more|greater)\s+than|<=?|≤)\s*([\d.]+)%?',
    }
    
    CURRENCY_PATTERN = r'\b(USD|EUR|GBP|Pounds Sterling|US Dollars|Euros)\b'
    
    def extract(self, text: str) -> ExtractionResult:
        """
        Extract deal data using regex patterns.
        
        Args:
            text: Document text
            
        Returns:
            ExtractionResult with extracted data
        """
        result = ExtractionResult(ai_extracted=False)
        
        # Extract borrower name - try multiple patterns
        for pattern in self.BORROWER_PATTERNS:
            borrower_match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
            if borrower_match:
                result.borrower_name = borrower_match.group(1).strip()
                break
        
        # Extract currency
        currency = "USD"
        currency_match = re.search(self.CURRENCY_PATTERN, text, re.IGNORECASE)
        if currency_match:
            curr = currency_match.group(1).upper()
            if curr in ["GBP", "POUNDS STERLING"]:
                currency = "GBP"
            elif curr in ["EUR", "EUROS"]:
                currency = "EUR"
            else:
                currency = "USD"
        result.currency = currency
        
        # Extract loan amount - try multiple patterns
        amounts = []
        for pattern in self.AMOUNT_PATTERNS:
            amount_matches = re.findall(pattern, text, re.IGNORECASE)
            for match in amount_matches:
                try:
                    amt = float(match.replace(",", ""))
                    amounts.append(amt)
                except:
                    pass
        
        if amounts:
            # Take the largest amount found (likely the facility amount)
            result.loan_amount = Decimal(str(max(amounts)))
        
        # Extract interest rate - try multiple patterns
        for pattern in self.RATE_PATTERNS:
            rate_match = re.search(pattern, text, re.IGNORECASE)
            if rate_match:
                # Detect base rate type
                base_rate = "SOFR"
                if "SONIA" in text.upper():
                    base_rate = "SONIA"
                elif "LIBOR" in text.upper():
                    base_rate = "LIBOR"
                elif "EURIBOR" in text.upper():
                    base_rate = "EURIBOR"
                
                margin = float(rate_match.group(1))
                result.interest_rate = {
                    "base_rate": base_rate,
                    "margin": margin,
                    "all_in_rate": None,
                    "floor": None
                }
                break
        
        # Extract covenants
        covenants = []
        for name, pattern in self.COVENANT_PATTERNS.items():
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                threshold = float(match.group(1))
                operator = "lte" if any(x in match.group(0).lower() for x in ["not more", "not exceed", "not greater", "<", "≤"]) else "gte"
                covenants.append({
                    "name": name,
                    "type": "financial",
                    "description": f"{name} covenant",
                    "threshold_value": threshold,
                    "threshold_operator": operator,
                    "threshold_max": None,
                    "test_frequency": "quarterly",
                    "cure_period_days": 30
                })
        result.covenants = covenants
        
        return result
