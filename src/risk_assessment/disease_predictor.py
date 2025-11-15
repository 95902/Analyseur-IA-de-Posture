"""
ML-based disease prediction using trained models
"""

import numpy as np
import joblib
import os
from typing import List, Dict
from datetime import date

from ..core.models import Animal
from ..animals.breed_database import BreedDatabase


class DiseasePredictor:
    """
    Machine Learning disease predictor

    Uses trained Random Forest or XGBoost model to predict disease probabilities
    """

    def __init__(
        self,
        model_path: str = "./data/ml_models/disease_predictor.pkl",
        breed_database: BreedDatabase = None
    ):
        """
        Initialize disease predictor

        Args:
            model_path: Path to trained ML model
            breed_database: Breed database for feature extraction
        """
        self.model_path = model_path
        self.breed_db = breed_database
        self.model = None
        self.disease_labels = [
            'obesity',
            'arthritis',
            'diabetes',
            'heart_disease',
            'kidney_disease',
            'cancer',
            'dental_disease',
            'allergies',
            'hip_dysplasia',
            'ear_infections'
        ]

        self._load_model()

    def _load_model(self):
        """Load trained ML model"""
        try:
            if os.path.exists(self.model_path):
                self.model = joblib.load(self.model_path)
            else:
                # Model not trained yet - use dummy predictor
                self.model = None
                print(f"Warning: ML model not found at {self.model_path}. Using rule-based predictions.")
        except Exception as e:
            print(f"Error loading model: {e}")
            self.model = None

    def predict_top_diseases(self, animal: Animal, n: int = 5) -> List[Dict]:
        """
        Predict top N most likely diseases

        Args:
            animal: Animal instance
            n: Number of top diseases to return

        Returns:
            List of disease predictions
        """
        if self.model is None:
            # Use rule-based predictions if model not available
            return self._rule_based_predictions(animal, n)

        # Extract features
        features = self._extract_features(animal)

        # Predict probabilities
        try:
            probabilities = self.model.predict_proba([features])[0]
        except Exception as e:
            print(f"Prediction error: {e}")
            return self._rule_based_predictions(animal, n)

        # Create disease-probability pairs
        predictions = []
        for disease, prob in zip(self.disease_labels, probabilities):
            if prob > 0.05:  # Threshold 5%
                predictions.append({
                    'disease': disease,
                    'probability': round(prob, 3),
                    'severity': self._get_disease_severity(disease),
                    'avg_treatment_cost': self._get_avg_cost(disease)
                })

        # Sort by probability
        predictions.sort(key=lambda x: x['probability'], reverse=True)

        return predictions[:n]

    def _extract_features(self, animal: Animal) -> np.ndarray:
        """
        Extract features for ML model

        Features include:
        - Age
        - Weight (normalized by breed)
        - Gender (binary)
        - Neutered (binary)
        - Number of chronic conditions
        - Number of surgeries
        - Number of allergies
        - Activity level (ordinal)
        - Breed risk scores

        Args:
            animal: Animal instance

        Returns:
            Feature vector
        """
        features = []

        # Age
        age = self._calculate_age_years(animal)
        features.append(age)

        # Weight (normalized by breed ideal)
        if self.breed_db:
            ideal_min, ideal_max = self.breed_db.get_ideal_weight_range(animal.breed)
            ideal_weight = (ideal_min + ideal_max) / 2
            weight_ratio = animal.weight_kg / ideal_weight
        else:
            weight_ratio = 1.0
        features.append(weight_ratio)

        # Gender (binary)
        features.append(1 if animal.gender.value == 'male' else 0)

        # Neutered (binary)
        features.append(1 if animal.neutered else 0)

        # Medical history counts
        features.append(len(animal.chronic_conditions or []))
        features.append(len(animal.surgeries or []))
        features.append(len(animal.allergies or []))

        # Activity level (ordinal)
        activity_map = {'low': 0, 'medium': 1, 'high': 2}
        activity_value = activity_map.get(
            animal.activity_level.value if animal.activity_level else 'medium',
            1
        )
        features.append(activity_value)

        return np.array(features)

    def _rule_based_predictions(self, animal: Animal, n: int) -> List[Dict]:
        """
        Fallback rule-based predictions when ML model unavailable

        Args:
            animal: Animal instance
            n: Number of predictions

        Returns:
            List of predictions
        """
        predictions = []

        # Get breed-specific risks
        if self.breed_db:
            genetic_risks = self.breed_db.get_genetic_risks(animal.breed)
            for disease, prob in genetic_risks.items():
                predictions.append({
                    'disease': disease,
                    'probability': prob,
                    'severity': self._get_disease_severity(disease),
                    'avg_treatment_cost': self._get_avg_cost(disease)
                })

        # Add age-related risks
        age = self._calculate_age_years(animal)
        if age > 7:
            predictions.append({
                'disease': 'arthritis',
                'probability': min(age / 15, 0.6),
                'severity': 'medium',
                'avg_treatment_cost': 1500
            })

        # Add weight-related risks
        if self.breed_db:
            ideal_min, ideal_max = self.breed_db.get_ideal_weight_range(animal.breed)
            ideal_weight = (ideal_min + ideal_max) / 2
            if animal.weight_kg > ideal_weight * 1.2:
                predictions.append({
                    'disease': 'obesity',
                    'probability': 0.7,
                    'severity': 'medium',
                    'avg_treatment_cost': 800
                })

        # Sort and return top N
        predictions.sort(key=lambda x: x['probability'], reverse=True)
        return predictions[:n]

    def _get_disease_severity(self, disease: str) -> str:
        """Get disease severity level"""
        severity_map = {
            'cancer': 'critical',
            'heart_disease': 'high',
            'kidney_disease': 'high',
            'diabetes': 'high',
            'hip_dysplasia': 'medium',
            'arthritis': 'medium',
            'obesity': 'medium',
            'dental_disease': 'low',
            'allergies': 'low',
            'ear_infections': 'low'
        }
        return severity_map.get(disease, 'medium')

    def _get_avg_cost(self, disease: str) -> float:
        """Get average treatment cost for disease"""
        cost_map = {
            'cancer': 5000,
            'heart_disease': 3000,
            'kidney_disease': 2500,
            'diabetes': 2000,
            'hip_dysplasia': 4000,
            'arthritis': 1500,
            'obesity': 800,
            'dental_disease': 600,
            'allergies': 500,
            'ear_infections': 300
        }
        return cost_map.get(disease, 1000)

    def _calculate_age_years(self, animal: Animal) -> float:
        """Calculate age in years"""
        today = date.today()
        age_days = (today - animal.birth_date).days
        return age_days / 365.25
