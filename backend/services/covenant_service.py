"""Covenant monitoring and breach detection service."""
from datetime import date, datetime
from decimal import Decimal
from typing import List, Optional
from models.covenant import Covenant, CovenantStatus, BreachStatus


class CovenantService:
    """Service for covenant monitoring and breach simulation."""
    
    # Remediation suggestions by covenant type
    REMEDIATION_SUGGESTIONS = {
        "Debt to Equity": [
            "Consider equity injection to reduce leverage",
            "Negotiate with lenders for covenant waiver",
            "Accelerate debt repayment schedule",
            "Review asset sale opportunities"
        ],
        "Interest Coverage": [
            "Review cost reduction opportunities",
            "Explore revenue enhancement initiatives",
            "Consider interest rate hedging",
            "Negotiate interest rate reduction with lenders"
        ],
        "Current Ratio": [
            "Accelerate accounts receivable collection",
            "Extend accounts payable terms",
            "Consider short-term financing options",
            "Review inventory management"
        ],
        "Debt Service Coverage": [
            "Improve operating cash flow",
            "Restructure debt payment schedule",
            "Consider refinancing options",
            "Review capital expenditure timing"
        ],
        "default": [
            "Contact lender to discuss covenant status",
            "Prepare detailed remediation plan",
            "Review cure period options",
            "Consider covenant amendment request"
        ]
    }
    
    def calculate_days_until_test(self, test_date: Optional[date]) -> Optional[int]:
        """
        Calculate days until next covenant test date.
        
        Args:
            test_date: Next test date
            
        Returns:
            Number of days until test, or None if no date
        """
        if not test_date:
            return None
        
        today = date.today()
        delta = test_date - today
        return delta.days
    
    def check_breach(
        self, 
        covenant: Covenant, 
        simulated_value: Decimal
    ) -> BreachStatus:
        """
        Check if a simulated value breaches the covenant threshold.
        
        Args:
            covenant: Covenant to check
            simulated_value: Value to test against threshold
            
        Returns:
            Breach status: 'compliant', 'warning', or 'breach'
        """
        if covenant.threshold_value is None:
            return "compliant"
        
        threshold = covenant.threshold_value
        operator = covenant.threshold_operator or "gte"
        
        # Check based on operator
        is_breach = False
        is_warning = False
        
        if operator == "gte":
            # Value must be >= threshold
            is_breach = simulated_value < threshold
            # Warning if within 10% of threshold
            warning_threshold = threshold * Decimal("0.9")
            is_warning = not is_breach and simulated_value < threshold * Decimal("1.1")
            
        elif operator == "lte":
            # Value must be <= threshold
            is_breach = simulated_value > threshold
            # Warning if within 10% of threshold
            is_warning = not is_breach and simulated_value > threshold * Decimal("0.9")
            
        elif operator == "eq":
            # Value must equal threshold (with small tolerance)
            tolerance = threshold * Decimal("0.05")
            is_breach = abs(simulated_value - threshold) > tolerance
            is_warning = not is_breach and abs(simulated_value - threshold) > tolerance * Decimal("0.5")
            
        elif operator == "between":
            # Value must be between threshold_value and threshold_max
            max_val = covenant.threshold_max or threshold
            is_breach = simulated_value < threshold or simulated_value > max_val
            # Warning if near boundaries
            range_size = max_val - threshold
            buffer = range_size * Decimal("0.1")
            is_warning = not is_breach and (
                simulated_value < threshold + buffer or 
                simulated_value > max_val - buffer
            )
        
        if is_breach:
            return "breach"
        elif is_warning:
            return "warning"
        return "compliant"
    
    def get_remediation_steps(self, covenant: Covenant) -> List[str]:
        """
        Get suggested remediation steps for a covenant breach.
        
        Args:
            covenant: Covenant that is breached
            
        Returns:
            List of remediation suggestions
        """
        # Try to match covenant name to known types
        name_lower = covenant.name.lower()
        
        for key, suggestions in self.REMEDIATION_SUGGESTIONS.items():
            if key.lower() in name_lower:
                return suggestions
        
        return self.REMEDIATION_SUGGESTIONS["default"]
    
    def get_covenant_status(
        self, 
        covenant: Covenant, 
        simulated_value: Optional[Decimal] = None
    ) -> CovenantStatus:
        """
        Get full status for a covenant including breach check and remediation.
        
        Args:
            covenant: Covenant to check
            simulated_value: Optional simulated metric value
            
        Returns:
            CovenantStatus with all status information
        """
        days_until_test = self.calculate_days_until_test(covenant.next_test_date)
        
        status: BreachStatus = "compliant"
        remediation_steps = []
        
        if simulated_value is not None:
            status = self.check_breach(covenant, simulated_value)
            if status in ("breach", "warning"):
                remediation_steps = self.get_remediation_steps(covenant)
        
        return CovenantStatus(
            covenant=covenant,
            status=status,
            days_until_test=days_until_test,
            simulated_value=simulated_value,
            remediation_steps=remediation_steps
        )
    
    def simulate_all_covenants(
        self, 
        covenants: List[Covenant], 
        metrics: dict[str, Decimal]
    ) -> List[CovenantStatus]:
        """
        Simulate breach status for all covenants given metric values.
        
        Args:
            covenants: List of covenants to check
            metrics: Map of covenant names to simulated values
            
        Returns:
            List of CovenantStatus for each covenant
        """
        results = []
        
        for covenant in covenants:
            # Try to find matching metric by name
            simulated_value = None
            name_lower = covenant.name.lower()
            
            for metric_name, value in metrics.items():
                if metric_name.lower() in name_lower or name_lower in metric_name.lower():
                    simulated_value = value
                    break
            
            status = self.get_covenant_status(covenant, simulated_value)
            results.append(status)
        
        return results
    
    def categorize_covenants(
        self, 
        covenants: List[Covenant]
    ) -> dict[str, List[Covenant]]:
        """
        Categorize covenants by type.
        
        Args:
            covenants: List of covenants
            
        Returns:
            Dictionary mapping type to list of covenants
        """
        categories = {
            "financial": [],
            "operational": [],
            "reporting": []
        }
        
        for covenant in covenants:
            cov_type = covenant.type
            if cov_type in categories:
                categories[cov_type].append(covenant)
            else:
                # Default to financial if unknown type
                categories["financial"].append(covenant)
        
        return categories
