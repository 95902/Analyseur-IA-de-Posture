"""
Dynamic pricing engine - personalized premium calculation
"""

from typing import Dict
from datetime import date

from ..core.models import Animal
from ..animals.breed_database import BreedDatabase
from ..risk_assessment.risk_calculator import RiskCalculator


class DynamicPricingEngine:
    """
    Dynamic pricing engine with risk-based adjustments

    Pricing components:
    1. Base premium (breed, size)
    2. Risk adjustment (health risk score)
    3. Age adjustment
    4. Prevention bonus (healthy behaviors)
    5. History malus (past claims)
    6. Coverage multiplier
    """

    def __init__(
        self,
        base_prices: Dict,
        breed_database: BreedDatabase,
        risk_calculator: RiskCalculator
    ):
        """
        Initialize pricing engine

        Args:
            base_prices: Base prices by category
                {
                    'dog': {'small': 20, 'medium': 25, 'large': 30, 'giant': 35},
                    'cat': {'all': 18}
                }
            breed_database: Breed database instance
            risk_calculator: Risk calculator instance
        """
        self.base_prices = base_prices
        self.breed_db = breed_database
        self.risk_calculator = risk_calculator

    def calculate_premium(
        self,
        animal: Animal,
        coverage_level: str = 'standard',
        payment_frequency: str = 'monthly',
        policy_history: Dict = None
    ) -> Dict:
        """
        Calculate personalized insurance premium

        Args:
            animal: Animal instance
            coverage_level: Coverage level ('basic', 'standard', 'premium', 'elite')
            payment_frequency: Payment frequency ('monthly', 'quarterly', 'annual')
            policy_history: Optional policy history for bonus/malus

        Returns:
            Premium calculation breakdown
        """
        # 1. Get base premium
        base = self._get_base_price(animal)

        # 2. Risk assessment
        risk_assessment = self.risk_calculator.calculate_comprehensive_risk(animal)
        risk_score = risk_assessment['global_risk_score']

        # Risk adjustment (0% to +50%)
        risk_adjustment = base * (risk_score / 100) * 0.5

        # 3. Age adjustment
        age_adjustment = self._calculate_age_adjustment(animal, base)

        # 4. Prevention bonus
        prevention_bonus = self._calculate_prevention_bonus(animal, base)

        # 5. History malus
        history_malus = self._calculate_history_malus(animal, base)

        # 6. Coverage multiplier
        coverage_multipliers = {
            'basic': 0.7,      # 70% coverage, low limits
            'standard': 1.0,   # Standard coverage
            'premium': 1.3,    # 130% - higher limits, lower deductible
            'elite': 1.6       # 160% - best coverage
        }
        coverage_mult = coverage_multipliers.get(coverage_level, 1.0)

        # Calculate subtotal
        subtotal = (
            base +
            risk_adjustment +
            age_adjustment +
            prevention_bonus +
            history_malus
        )

        # Apply coverage multiplier
        monthly_premium = subtotal * coverage_mult

        # Round to 2 decimals
        monthly_premium = round(monthly_premium, 2)

        # Calculate annual
        annual_premium = round(monthly_premium * 12, 2)

        # Payment frequency adjustment
        if payment_frequency == 'quarterly':
            quarterly_premium = round(monthly_premium * 3 * 0.98, 2)  # 2% discount
        elif payment_frequency == 'annual':
            annual_premium = round(monthly_premium * 12 * 0.95, 2)  # 5% discount

        return {
            'base_premium': round(base, 2),
            'risk_adjustment': round(risk_adjustment, 2),
            'age_adjustment': round(age_adjustment, 2),
            'prevention_bonus': round(prevention_bonus, 2),
            'history_malus': round(history_malus, 2),
            'coverage_level': coverage_level,
            'coverage_multiplier': coverage_mult,
            'subtotal': round(subtotal, 2),
            'final_monthly_premium': monthly_premium,
            'annual_premium': annual_premium,
            'payment_frequency': payment_frequency,
            'risk_category': risk_assessment['risk_category'],
            'breakdown': {
                'base_pct': round((base / subtotal) * 100, 1) if subtotal > 0 else 0,
                'risk_pct': round((risk_adjustment / subtotal) * 100, 1) if subtotal > 0 else 0,
                'age_pct': round((age_adjustment / subtotal) * 100, 1) if subtotal > 0 else 0,
            }
        }

    def _get_base_price(self, animal: Animal) -> float:
        """
        Get base premium based on species and size

        Args:
            animal: Animal instance

        Returns:
            Base premium amount
        """
        species = animal.species.value
        size = self.breed_db.get_size_category(animal.breed)

        if species == 'dog':
            prices = self.base_prices.get('dog', {})
            return prices.get(size, 25.0)
        elif species == 'cat':
            prices = self.base_prices.get('cat', {})
            return prices.get('all', 18.0)

        return 20.0  # Default

    def _calculate_age_adjustment(self, animal: Animal, base_premium: float) -> float:
        """
        Calculate age-based adjustment

        Premiums increase with age due to higher health risks

        Args:
            animal: Animal instance
            base_premium: Base premium amount

        Returns:
            Age adjustment amount (positive)
        """
        age = self._calculate_age_years(animal)

        # Age multipliers
        if age < 1:
            # Puppies/kittens - higher due to vaccination, training needs
            return base_premium * 0.15
        elif age < 3:
            # Young adult - lowest rates
            return base_premium * 0.0
        elif age < 7:
            # Adult - standard
            return base_premium * 0.05
        elif age < 10:
            # Senior - increased rates
            return base_premium * 0.20
        else:
            # Very senior - highest rates
            return base_premium * 0.40

    def _calculate_prevention_bonus(self, animal: Animal, base_premium: float) -> float:
        """
        Calculate bonus for preventive care (negative adjustment)

        Rewards:
        - Up-to-date vaccinations
        - Ideal weight
        - Regular activity (IoT device)
        - Recent checkups

        Args:
            animal: Animal instance
            base_premium: Base premium amount

        Returns:
            Bonus amount (negative value)
        """
        bonus = 0.0

        # Vaccinations up to date (-5%)
        if self._are_vaccinations_current(animal):
            bonus -= base_premium * 0.05

        # Ideal weight (-5%)
        if self._is_ideal_weight(animal):
            bonus -= base_premium * 0.05

        # IoT device connected and active (-5%)
        if animal.wearable_device_id and animal.activity_level:
            if animal.activity_level.value == 'high' or animal.activity_level.value == 'medium':
                bonus -= base_premium * 0.05

        # Recent checkup (-5%)
        if self._has_recent_checkup(animal):
            bonus -= base_premium * 0.05

        # Maximum bonus: -20%
        return max(bonus, -base_premium * 0.20)

    def _calculate_history_malus(self, animal: Animal, base_premium: float) -> float:
        """
        Calculate malus based on medical history

        Penalties for:
        - Chronic conditions
        - Past surgeries
        - High-cost treatments

        Args:
            animal: Animal instance
            base_premium: Base premium amount

        Returns:
            Malus amount (positive value)
        """
        malus = 0.0

        # Chronic conditions (+5% each, max 20%)
        chronic_count = len(animal.chronic_conditions or [])
        malus += min(chronic_count * base_premium * 0.05, base_premium * 0.20)

        # Past surgeries (+3% each, max 15%)
        surgery_count = len(animal.surgeries or [])
        malus += min(surgery_count * base_premium * 0.03, base_premium * 0.15)

        return malus

    def _are_vaccinations_current(self, animal: Animal) -> bool:
        """Check if vaccinations are up to date"""
        vaccinations = animal.vaccinations or []

        if not vaccinations:
            return False

        # Check if any vaccination is recent (within last 12 months)
        today = date.today()
        for vacc in vaccinations:
            vacc_date = vacc.get('date')
            if vacc_date:
                if isinstance(vacc_date, str):
                    vacc_date = date.fromisoformat(vacc_date)

                from datetime import timedelta
                if (today - vacc_date).days < 365:
                    return True

        return False

    def _is_ideal_weight(self, animal: Animal) -> bool:
        """Check if animal is at ideal weight"""
        ideal_min, ideal_max = self.breed_db.get_ideal_weight_range(animal.breed)
        return ideal_min <= animal.weight_kg <= ideal_max

    def _has_recent_checkup(self, animal: Animal) -> bool:
        """Check if animal had recent vet checkup"""
        visits = animal.veterinary_visits or []

        if not visits:
            return False

        # Check for visit in last 12 months
        today = date.today()
        for visit in visits:
            visit_date = visit.get('date')
            if visit_date:
                if isinstance(visit_date, str):
                    visit_date = date.fromisoformat(visit_date)

                from datetime import timedelta
                if (today - visit_date).days < 365:
                    return True

        return False

    def _calculate_age_years(self, animal: Animal) -> float:
        """Calculate age in years"""
        today = date.today()
        age_days = (today - animal.birth_date).days
        return age_days / 365.25

    def estimate_lifetime_value(self, animal: Animal, years: int = 10) -> Dict:
        """
        Estimate customer lifetime value

        Args:
            animal: Animal instance
            years: Number of years to project

        Returns:
            Lifetime value estimation
        """
        current_premium = self.calculate_premium(animal)
        monthly_premium = current_premium['final_monthly_premium']

        # Estimate annual escalation (3% per year due to aging)
        total_value = 0
        for year in range(years):
            annual_premium = monthly_premium * 12 * (1.03 ** year)
            total_value += annual_premium

        return {
            'years_projected': years,
            'current_monthly_premium': monthly_premium,
            'estimated_lifetime_value': round(total_value, 2),
            'average_annual_premium': round(total_value / years, 2)
        }
