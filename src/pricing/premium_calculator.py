"""
Premium calculator - Main interface for all pricing calculations
"""

from typing import Dict, Optional
from ..core.models import Animal, InsurancePolicy
from ..animals.breed_database import BreedDatabase
from ..risk_assessment.risk_calculator import RiskCalculator
from .dynamic_pricing import DynamicPricingEngine
from .bonus_malus import BonusMalusSystem


class PremiumCalculator:
    """
    Main premium calculator combining all pricing components
    """

    def __init__(
        self,
        breed_database: BreedDatabase,
        risk_calculator: RiskCalculator
    ):
        """
        Initialize premium calculator

        Args:
            breed_database: Breed database instance
            risk_calculator: Risk calculator instance
        """
        self.breed_db = breed_database
        self.risk_calculator = risk_calculator

        # Base prices
        base_prices = {
            'dog': {
                'small': 20.0,    # <10kg
                'medium': 25.0,   # 10-25kg
                'large': 30.0,    # 25-45kg
                'giant': 35.0     # >45kg
            },
            'cat': {
                'all': 18.0
            }
        }

        self.pricing_engine = DynamicPricingEngine(
            base_prices,
            breed_database,
            risk_calculator
        )
        self.bonus_malus = BonusMalusSystem()

    def calculate_quote(
        self,
        animal: Animal,
        coverage_level: str = 'standard',
        payment_frequency: str = 'monthly'
    ) -> Dict:
        """
        Calculate insurance quote for new customer

        Args:
            animal: Animal instance
            coverage_level: Coverage level
            payment_frequency: Payment frequency

        Returns:
            Complete quote
        """
        # Calculate base premium
        premium = self.pricing_engine.calculate_premium(
            animal,
            coverage_level,
            payment_frequency
        )

        # Get coverage details
        coverage_details = self._get_coverage_details(coverage_level)

        # Risk assessment summary
        risk_assessment = self.risk_calculator.calculate_comprehensive_risk(animal)

        return {
            **premium,
            'coverage_details': coverage_details,
            'risk_summary': {
                'risk_score': risk_assessment['global_risk_score'],
                'risk_category': risk_assessment['risk_category'],
                'top_risks': risk_assessment['top_risks'][:3]
            },
            'quote_valid_days': 30
        }

    def calculate_renewal(
        self,
        policy: InsurancePolicy,
        animal: Animal,
        policy_history: Optional[Dict] = None
    ) -> Dict:
        """
        Calculate renewal premium with bonus/malus

        Args:
            policy: Current insurance policy
            animal: Animal instance
            policy_history: Policy history for bonus/malus

        Returns:
            Renewal calculation
        """
        # Calculate base new premium (may have changed due to age, etc.)
        new_base_premium = self.pricing_engine.calculate_premium(
            animal,
            policy.coverage_level,
            policy.payment_frequency
        )

        # Apply bonus/malus if history available
        if policy_history:
            adjustment = self.bonus_malus.calculate_annual_adjustment(
                policy_history,
                new_base_premium['final_monthly_premium']
            )

            final_premium = adjustment['new_monthly_premium']
            bonus_malus_info = adjustment
        else:
            final_premium = new_base_premium['final_monthly_premium']
            bonus_malus_info = None

        return {
            'current_premium': policy.current_premium,
            'new_base_premium': new_base_premium['final_monthly_premium'],
            'final_renewal_premium': final_premium,
            'change_amount': round(final_premium - policy.current_premium, 2),
            'change_pct': round(
                ((final_premium - policy.current_premium) / policy.current_premium) * 100, 1
            ) if policy.current_premium > 0 else 0,
            'bonus_malus': bonus_malus_info,
            'premium_breakdown': new_base_premium,
            'renewal_date': policy.renewal_date
        }

    def compare_coverage_levels(self, animal: Animal) -> Dict:
        """
        Compare all coverage levels

        Args:
            animal: Animal instance

        Returns:
            Comparison of all levels
        """
        levels = ['basic', 'standard', 'premium', 'elite']
        comparison = {}

        for level in levels:
            quote = self.calculate_quote(animal, coverage_level=level)
            coverage = self._get_coverage_details(level)

            comparison[level] = {
                'monthly_premium': quote['final_monthly_premium'],
                'annual_premium': quote['annual_premium'],
                'coverage': coverage
            }

        return comparison

    def _get_coverage_details(self, coverage_level: str) -> Dict:
        """
        Get coverage details for a level

        Args:
            coverage_level: Coverage level

        Returns:
            Coverage details
        """
        coverage_configs = {
            'basic': {
                'annual_limit': 3000,
                'deductible': 200,
                'reimbursement_rate': 0.70,
                'coverage_types': [
                    'Accidents',
                    'Illnesses',
                    'Basic surgery'
                ],
                'excluded': [
                    'Wellness care',
                    'Dental cleaning',
                    'Alternative medicine'
                ]
            },
            'standard': {
                'annual_limit': 7000,
                'deductible': 150,
                'reimbursement_rate': 0.80,
                'coverage_types': [
                    'Accidents',
                    'Illnesses',
                    'Surgery',
                    'Hospitalization',
                    'Diagnostic tests'
                ],
                'excluded': [
                    'Routine wellness',
                    'Pre-existing conditions'
                ]
            },
            'premium': {
                'annual_limit': 12000,
                'deductible': 100,
                'reimbursement_rate': 0.90,
                'coverage_types': [
                    'Accidents',
                    'Illnesses',
                    'Surgery',
                    'Hospitalization',
                    'Diagnostic tests',
                    'Specialist care',
                    'Chronic conditions',
                    'Wellness care allowance ($250/year)'
                ],
                'excluded': [
                    'Pre-existing conditions',
                    'Cosmetic procedures'
                ]
            },
            'elite': {
                'annual_limit': 20000,
                'deductible': 50,
                'reimbursement_rate': 1.0,
                'coverage_types': [
                    'Unlimited accidents & illnesses',
                    'Surgery & hospitalization',
                    'Specialist & emergency care',
                    'Chronic conditions',
                    'Hereditary conditions',
                    'Wellness care ($500/year)',
                    'Dental care',
                    'Alternative medicine',
                    'Behavioral therapy'
                ],
                'excluded': [
                    'Cosmetic procedures'
                ]
            }
        }

        return coverage_configs.get(coverage_level, coverage_configs['standard'])

    def estimate_claim_coverage(
        self,
        policy: InsurancePolicy,
        claim_amount: float
    ) -> Dict:
        """
        Estimate coverage for a claim

        Args:
            policy: Insurance policy
            claim_amount: Claim amount

        Returns:
            Coverage estimation
        """
        # Apply deductible
        amount_after_deductible = max(0, claim_amount - policy.deductible)

        # Apply reimbursement rate
        reimbursement = amount_after_deductible * policy.reimbursement_rate

        # Check annual limit
        remaining_limit = policy.annual_limit  # Would need to check year-to-date claims
        final_reimbursement = min(reimbursement, remaining_limit)

        out_of_pocket = claim_amount - final_reimbursement

        return {
            'claim_amount': claim_amount,
            'deductible': policy.deductible,
            'amount_after_deductible': amount_after_deductible,
            'reimbursement_rate': policy.reimbursement_rate,
            'calculated_reimbursement': reimbursement,
            'final_reimbursement': round(final_reimbursement, 2),
            'out_of_pocket': round(out_of_pocket, 2),
            'coverage_pct': round((final_reimbursement / claim_amount) * 100, 1) if claim_amount > 0 else 0
        }
