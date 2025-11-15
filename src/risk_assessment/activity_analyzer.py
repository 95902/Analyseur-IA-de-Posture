"""
Activity level and lifestyle risk analysis
"""

from typing import Dict, Optional
from datetime import datetime, timedelta
from ..core.models import Animal
from ..animals.breed_database import BreedDatabase


class ActivityAnalyzer:
    """
    Analyzes activity levels and lifestyle risks
    """

    def __init__(self, breed_database: BreedDatabase):
        """
        Initialize activity analyzer

        Args:
            breed_database: Breed database instance
        """
        self.breed_db = breed_database

    def calculate_activity_risk(self, animal: Animal) -> float:
        """
        Calculate risk based on activity level mismatch

        Compares actual activity to breed needs

        Args:
            animal: Animal instance

        Returns:
            Risk score 0-100
        """
        breed_needs = self.breed_db.get_activity_needs(animal.breed)
        actual_level = animal.activity_level.value if animal.activity_level else 'medium'

        # Activity mismatch matrix
        # Rows: breed needs, Cols: actual level
        risk_matrix = {
            'low': {'low': 10, 'medium': 15, 'high': 20},
            'medium': {'low': 40, 'medium': 15, 'high': 20},
            'high': {'low': 70, 'medium': 40, 'high': 15}
        }

        return risk_matrix.get(breed_needs, {}).get(actual_level, 30)

    def get_activity_recommendation(self, animal: Animal) -> Dict:
        """
        Get personalized activity recommendations

        Args:
            animal: Animal instance

        Returns:
            Activity recommendations
        """
        breed_needs = self.breed_db.get_activity_needs(animal.breed)
        current_level = animal.activity_level.value if animal.activity_level else 'medium'

        # Base recommendations by breed needs
        recommendations = {
            'low': {
                'daily_minutes': 20,
                'walks_per_day': 2,
                'intensity': 'light',
                'activities': ['Short walks', 'Indoor play', 'Mental stimulation games']
            },
            'medium': {
                'daily_minutes': 45,
                'walks_per_day': 2,
                'intensity': 'moderate',
                'activities': ['Brisk walks', 'Fetch', 'Swimming', 'Interactive toys']
            },
            'high': {
                'daily_minutes': 90,
                'walks_per_day': 3,
                'intensity': 'vigorous',
                'activities': ['Running', 'Agility training', 'Hiking', 'Extended fetch sessions']
            }
        }

        base_rec = recommendations.get(breed_needs, recommendations['medium'])

        # Adjust for age
        age = self._calculate_age_years(animal)
        if age > 10:
            base_rec['daily_minutes'] = int(base_rec['daily_minutes'] * 0.7)
            base_rec['intensity'] = 'light'
            base_rec['note'] = 'Reduced intensity for senior animal'

        # Adjust for weight
        weight_status = self._get_simple_weight_status(animal)
        if weight_status == 'overweight' or weight_status == 'obese':
            base_rec['daily_minutes'] = int(base_rec['daily_minutes'] * 1.2)
            base_rec['weight_note'] = 'Increased activity recommended for weight management'

        return {
            'breed_needs': breed_needs,
            'current_level': current_level,
            'mismatch': breed_needs != current_level,
            'recommendation': base_rec
        }

    def analyze_iot_activity_data(
        self,
        daily_steps: int,
        active_minutes: int,
        animal: Animal
    ) -> Dict:
        """
        Analyze IoT device activity data

        Args:
            daily_steps: Steps per day
            active_minutes: Active minutes per day
            animal: Animal instance

        Returns:
            Activity analysis
        """
        breed_needs = self.breed_db.get_activity_needs(animal.breed)

        # Target ranges by breed needs
        target_steps = {
            'low': (2000, 4000),
            'medium': (5000, 8000),
            'high': (8000, 12000)
        }

        target_active_min = {
            'low': (15, 30),
            'medium': (30, 60),
            'high': (60, 120)
        }

        min_steps, max_steps = target_steps.get(breed_needs, (5000, 8000))
        min_active, max_active = target_active_min.get(breed_needs, (30, 60))

        # Determine status
        steps_status = 'adequate'
        if daily_steps < min_steps:
            steps_status = 'insufficient'
        elif daily_steps > max_steps * 1.5:
            steps_status = 'excessive'

        active_status = 'adequate'
        if active_minutes < min_active:
            active_status = 'insufficient'
        elif active_minutes > max_active * 1.5:
            active_status = 'excessive'

        return {
            'daily_steps': daily_steps,
            'target_steps_range': [min_steps, max_steps],
            'steps_status': steps_status,
            'active_minutes': active_minutes,
            'target_active_range': [min_active, max_active],
            'active_status': active_status,
            'overall_assessment': 'good' if steps_status == 'adequate' and active_status == 'adequate' else 'needs_improvement'
        }

    def _calculate_age_years(self, animal: Animal) -> float:
        """Calculate age in years"""
        from datetime import date
        today = date.today()
        age_days = (today - animal.birth_date).days
        return age_days / 365.25

    def _get_simple_weight_status(self, animal: Animal) -> str:
        """Simple weight status check"""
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
