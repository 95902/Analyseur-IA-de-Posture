"""
Bonus/Malus system - annual premium adjustments based on claim history
"""

from typing import List, Dict
from datetime import date, datetime


class BonusMalusSystem:
    """
    Bonus/Malus system similar to auto insurance

    - Bonus: Reduction for years without claims
    - Malus: Increase for claims filed
    - Prevention bonus: Additional rewards for healthy behaviors
    """

    def __init__(self):
        """Initialize bonus/malus system"""
        # Bonus levels (0-4): percentage multiplier
        self.bonus_levels = {
            0: 1.00,  # Neutral (new customer or recent claim)
            1: 0.95,  # 5% bonus (1 year no claims)
            2: 0.90,  # 10% bonus (2 years no claims)
            3: 0.85,  # 15% bonus (3 years no claims)
            4: 0.80   # 20% bonus (4+ years no claims) - max
        }

    def calculate_annual_adjustment(
        self,
        policy_history: List[Dict],
        current_premium: float
    ) -> Dict:
        """
        Calculate annual premium adjustment

        Args:
            policy_history: List of policy year data
                [
                    {
                        'year': 2023,
                        'claims_count': 0,
                        'claims_total': 0.0,
                        'prevention_score': 85
                    },
                    ...
                ]
            current_premium: Current monthly premium

        Returns:
            Adjustment calculation
        """
        # Count years without claims
        years_no_claims = self._count_years_without_claims(policy_history)

        # Calculate prevention score (average of recent years)
        prevention_score = self._calculate_prevention_score(policy_history)

        # Determine bonus level (0-4)
        bonus_level = min(years_no_claims, 4)

        # Get base multiplier
        base_multiplier = self.bonus_levels[bonus_level]

        # Prevention bonus (additional 0-5% off)
        prevention_bonus = 0.0
        if prevention_score >= 90:
            prevention_bonus = 0.05
        elif prevention_score >= 80:
            prevention_bonus = 0.03
        elif prevention_score >= 70:
            prevention_bonus = 0.01

        # Malus for high claim frequency
        malus_pct = self._calculate_malus(policy_history)

        # Final multiplier
        final_multiplier = base_multiplier - prevention_bonus + malus_pct

        # Ensure within bounds (0.75 - 1.30)
        final_multiplier = max(0.75, min(final_multiplier, 1.30))

        # Calculate new premium
        new_monthly_premium = current_premium * final_multiplier

        return {
            'years_no_claims': years_no_claims,
            'bonus_level': bonus_level,
            'prevention_score': prevention_score,
            'base_multiplier': round(base_multiplier, 2),
            'prevention_bonus': round(prevention_bonus, 2),
            'malus_pct': round(malus_pct, 2),
            'final_multiplier': round(final_multiplier, 2),
            'current_monthly_premium': round(current_premium, 2),
            'new_monthly_premium': round(new_monthly_premium, 2),
            'adjustment_amount': round(new_monthly_premium - current_premium, 2),
            'adjustment_pct': round((final_multiplier - 1.0) * 100, 1),
            'message': self._get_adjustment_message(final_multiplier)
        }

    def _count_years_without_claims(self, policy_history: List[Dict]) -> int:
        """
        Count consecutive years without claims

        Args:
            policy_history: List of policy years

        Returns:
            Number of consecutive claim-free years
        """
        if not policy_history:
            return 0

        # Sort by year descending (most recent first)
        sorted_history = sorted(policy_history, key=lambda x: x['year'], reverse=True)

        years_no_claims = 0
        for year_data in sorted_history:
            if year_data.get('claims_count', 0) == 0:
                years_no_claims += 1
            else:
                # Claims found, stop counting
                break

        return years_no_claims

    def _calculate_prevention_score(self, policy_history: List[Dict]) -> float:
        """
        Calculate prevention score from recent history

        Prevention score factors:
        - Regular checkups
        - Vaccinations up to date
        - Weight management
        - Activity tracking

        Args:
            policy_history: List of policy years

        Returns:
            Prevention score 0-100
        """
        if not policy_history:
            return 50  # Neutral score

        # Get recent years (last 2 years)
        sorted_history = sorted(policy_history, key=lambda x: x['year'], reverse=True)
        recent_years = sorted_history[:2]

        # Average prevention score
        scores = [year.get('prevention_score', 50) for year in recent_years]
        avg_score = sum(scores) / len(scores)

        return avg_score

    def _calculate_malus(self, policy_history: List[Dict]) -> float:
        """
        Calculate malus for excessive claims

        Args:
            policy_history: List of policy years

        Returns:
            Malus percentage (0.0 - 0.30)
        """
        if not policy_history:
            return 0.0

        # Look at last 3 years
        sorted_history = sorted(policy_history, key=lambda x: x['year'], reverse=True)
        recent_years = sorted_history[:3]

        total_claims = sum(year.get('claims_count', 0) for year in recent_years)
        total_claim_amount = sum(year.get('claims_total', 0.0) for year in recent_years)

        malus = 0.0

        # Claims count malus
        if total_claims >= 5:
            malus += 0.20  # Very high frequency
        elif total_claims >= 3:
            malus += 0.10  # High frequency
        elif total_claims >= 2:
            malus += 0.05  # Moderate frequency

        # High-value claims malus
        if total_claim_amount > 10000:
            malus += 0.10

        # Cap malus at 30%
        return min(malus, 0.30)

    def _get_adjustment_message(self, multiplier: float) -> str:
        """
        Get user-friendly message about adjustment

        Args:
            multiplier: Final multiplier

        Returns:
            Message string
        """
        if multiplier < 0.85:
            return "🎉 Excellent! Maximum bonus applied for claim-free years and preventive care"
        elif multiplier < 1.0:
            return "👍 Great! Premium reduced due to no claims and good preventive care"
        elif multiplier == 1.0:
            return "➡️ Premium unchanged"
        elif multiplier < 1.15:
            return "⚠️ Slight premium increase due to recent claims"
        else:
            return "⚠️ Significant premium increase due to claim history"

    def simulate_future_adjustments(
        self,
        current_premium: float,
        years: int = 5,
        claims_per_year: int = 0
    ) -> List[Dict]:
        """
        Simulate future premium adjustments

        Args:
            current_premium: Current monthly premium
            years: Number of years to simulate
            claims_per_year: Expected claims per year

        Returns:
            List of yearly projections
        """
        projections = []
        policy_history = []

        premium = current_premium

        for year in range(1, years + 1):
            # Add year to history
            year_data = {
                'year': 2024 + year,
                'claims_count': claims_per_year,
                'claims_total': claims_per_year * 500,  # Assume $500 avg claim
                'prevention_score': 85  # Assume good prevention
            }
            policy_history.append(year_data)

            # Calculate adjustment
            adjustment = self.calculate_annual_adjustment(policy_history, premium)

            projections.append({
                'year': year,
                'monthly_premium': adjustment['new_monthly_premium'],
                'annual_premium': adjustment['new_monthly_premium'] * 12,
                'bonus_level': adjustment['bonus_level'],
                'adjustment_pct': adjustment['adjustment_pct']
            })

            # Update premium for next year
            premium = adjustment['new_monthly_premium']

        return projections

    def get_bonus_level_info(self, level: int) -> Dict:
        """
        Get information about a bonus level

        Args:
            level: Bonus level (0-4)

        Returns:
            Level information
        """
        level = max(0, min(level, 4))

        descriptions = {
            0: "No bonus - New policy or recent claim",
            1: "5% bonus - 1 year claim-free",
            2: "10% bonus - 2 years claim-free",
            3: "15% bonus - 3 years claim-free",
            4: "20% bonus - 4+ years claim-free (maximum)"
        }

        return {
            'level': level,
            'multiplier': self.bonus_levels[level],
            'discount_pct': round((1.0 - self.bonus_levels[level]) * 100, 0),
            'description': descriptions[level],
            'years_required': level,
            'next_level': level + 1 if level < 4 else None
        }
