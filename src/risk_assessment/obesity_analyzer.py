"""
Obesity and weight risk analysis
"""

from typing import Dict
from ..core.models import Animal
from ..animals.breed_database import BreedDatabase


class ObesityAnalyzer:
    """
    Analyzes obesity risk and weight-related health issues
    """

    def __init__(self, breed_database: BreedDatabase):
        """
        Initialize obesity analyzer

        Args:
            breed_database: Breed database instance
        """
        self.breed_db = breed_database

    def calculate_obesity_risk(self, animal: Animal) -> float:
        """
        Calculate obesity risk score

        Args:
            animal: Animal instance

        Returns:
            Risk score 0-100
        """
        ideal_min, ideal_max = self.breed_db.get_ideal_weight_range(animal.breed)
        ideal_weight = (ideal_min + ideal_max) / 2

        # Calculate weight deviation percentage
        weight_diff_pct = ((animal.weight_kg - ideal_weight) / ideal_weight) * 100

        # Score based on deviation
        if weight_diff_pct < -20:
            # Severe underweight
            return 85
        elif weight_diff_pct < -10:
            # Underweight
            return 40
        elif weight_diff_pct < 10:
            # Ideal weight
            return 5
        elif weight_diff_pct < 20:
            # Slightly overweight
            return 30
        elif weight_diff_pct < 30:
            # Moderately overweight
            return 60
        else:
            # Obese
            return 95

    def get_weight_status(self, animal: Animal) -> str:
        """
        Get weight status category

        Args:
            animal: Animal instance

        Returns:
            Status: 'underweight', 'ideal', 'overweight', 'obese'
        """
        ideal_min, ideal_max = self.breed_db.get_ideal_weight_range(animal.breed)
        ideal_weight = (ideal_min + ideal_max) / 2

        weight_ratio = animal.weight_kg / ideal_weight

        if weight_ratio < 0.85:
            return 'underweight'
        elif weight_ratio < 1.15:
            return 'ideal'
        elif weight_ratio < 1.30:
            return 'overweight'
        else:
            return 'obese'

    def calculate_ideal_weight(self, animal: Animal) -> Dict:
        """
        Calculate ideal weight and current deviation

        Args:
            animal: Animal instance

        Returns:
            Weight analysis
        """
        ideal_min, ideal_max = self.breed_db.get_ideal_weight_range(animal.breed)
        ideal_weight = (ideal_min + ideal_max) / 2

        deviation_kg = animal.weight_kg - ideal_weight
        deviation_pct = (deviation_kg / ideal_weight) * 100

        return {
            'current_weight_kg': animal.weight_kg,
            'ideal_weight_kg': round(ideal_weight, 1),
            'ideal_range_kg': [ideal_min, ideal_max],
            'deviation_kg': round(deviation_kg, 1),
            'deviation_pct': round(deviation_pct, 1),
            'status': self.get_weight_status(animal)
        }

    def estimate_health_impact(self, animal: Animal) -> Dict:
        """
        Estimate health impact of current weight

        Args:
            animal: Animal instance

        Returns:
            Health impact assessment
        """
        status = self.get_weight_status(animal)

        impact = {
            'status': status,
            'risks': [],
            'severity': 'low'
        }

        if status == 'obese':
            impact['severity'] = 'high'
            impact['risks'] = [
                'Diabetes mellitus',
                'Arthritis and joint problems',
                'Heart disease',
                'Respiratory difficulties',
                'Reduced lifespan (up to 2.5 years)',
                'Heat intolerance',
                'Liver disease'
            ]
        elif status == 'overweight':
            impact['severity'] = 'medium'
            impact['risks'] = [
                'Increased joint stress',
                'Reduced stamina',
                'Increased diabetes risk',
                'Potential breathing issues'
            ]
        elif status == 'underweight':
            impact['severity'] = 'medium'
            impact['risks'] = [
                'Malnutrition',
                'Weakened immune system',
                'Muscle loss',
                'Possible underlying disease'
            ]
        else:
            impact['severity'] = 'low'
            impact['risks'] = []

        return impact

    def calculate_target_weight_loss(self, animal: Animal, months: int = 6) -> Dict:
        """
        Calculate safe weight loss target

        Healthy weight loss: 1-2% body weight per week

        Args:
            animal: Animal instance
            months: Time frame for weight loss (default 6 months)

        Returns:
            Weight loss plan
        """
        ideal_min, ideal_max = self.breed_db.get_ideal_weight_range(animal.breed)
        target_weight = (ideal_min + ideal_max) / 2

        current_weight = animal.weight_kg
        total_loss_needed = current_weight - target_weight

        if total_loss_needed <= 0:
            return {
                'needs_weight_loss': False,
                'message': 'Animal is at or below ideal weight'
            }

        # Safe loss rate: 1.5% per week
        weekly_loss = current_weight * 0.015
        weeks_needed = total_loss_needed / weekly_loss

        # Calculate for given timeframe
        weeks_available = months * 4
        achievable_loss = weekly_loss * weeks_available

        return {
            'needs_weight_loss': True,
            'current_weight_kg': current_weight,
            'target_weight_kg': round(target_weight, 1),
            'total_loss_needed_kg': round(total_loss_needed, 1),
            'weekly_loss_goal_kg': round(weekly_loss, 2),
            'weeks_to_target': int(weeks_needed),
            'months_to_target': round(weeks_needed / 4, 1),
            'achievable_in_timeframe': achievable_loss >= total_loss_needed,
            f'loss_in_{months}_months_kg': round(min(achievable_loss, total_loss_needed), 1)
        }
