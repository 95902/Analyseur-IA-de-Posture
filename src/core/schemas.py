"""
Pydantic Schemas for API validation and serialization
"""

from pydantic import BaseModel, EmailStr, validator, Field
from datetime import date, datetime
from typing import Optional, List, Dict, Any
from enum import Enum


class UserRoleEnum(str, Enum):
    """User roles"""
    CUSTOMER = "customer"
    VET = "vet"
    ADMIN = "admin"
    SUPPORT = "support"


class AnimalSpeciesEnum(str, Enum):
    """Animal species"""
    DOG = "dog"
    CAT = "cat"


class GenderEnum(str, Enum):
    """Gender types"""
    MALE = "male"
    FEMALE = "female"


class ActivityLevelEnum(str, Enum):
    """Activity levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


# User Schemas
class UserBase(BaseModel):
    email: EmailStr
    full_name: Optional[str] = None
    phone: Optional[str] = None


class UserCreate(UserBase):
    password: str


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    password: Optional[str] = None


class UserResponse(UserBase):
    id: int
    role: UserRoleEnum
    is_active: bool
    is_verified: bool
    created_at: datetime

    class Config:
        from_attributes = True


# Animal Schemas
class AnimalBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    species: AnimalSpeciesEnum
    breed: str
    birth_date: date
    gender: GenderEnum
    neutered: bool = False
    weight_kg: float = Field(..., gt=0, lt=150)
    microchip_id: Optional[str] = None
    blood_type: Optional[str] = None
    allergies: List[str] = []
    chronic_conditions: List[str] = []
    medications: List[Dict[str, Any]] = []
    activity_level: Optional[ActivityLevelEnum] = ActivityLevelEnum.MEDIUM
    temperament: Optional[str] = None
    diet_type: Optional[str] = None

    @validator('weight_kg')
    def validate_weight(cls, v, values):
        """Validate weight is coherent with species"""
        species = values.get('species')
        if species == AnimalSpeciesEnum.CAT and (v < 1 or v > 15):
            raise ValueError('Cat weight must be between 1 and 15 kg')
        elif species == AnimalSpeciesEnum.DOG and (v < 1 or v > 100):
            raise ValueError('Dog weight must be between 1 and 100 kg')
        return v


class AnimalCreate(AnimalBase):
    pass


class AnimalUpdate(BaseModel):
    name: Optional[str] = None
    weight_kg: Optional[float] = None
    neutered: Optional[bool] = None
    allergies: Optional[List[str]] = None
    chronic_conditions: Optional[List[str]] = None
    medications: Optional[List[Dict[str, Any]]] = None
    activity_level: Optional[ActivityLevelEnum] = None
    diet_type: Optional[str] = None


class AnimalResponse(AnimalBase):
    id: int
    owner_id: int
    age_years: float
    is_senior: bool
    last_risk_score: Optional[float] = None
    created_at: datetime

    class Config:
        from_attributes = True


# Insurance Policy Schemas
class CoverageLevelEnum(str, Enum):
    """Coverage levels"""
    BASIC = "basic"
    STANDARD = "standard"
    PREMIUM = "premium"
    ELITE = "elite"


class PolicyStatusEnum(str, Enum):
    """Policy status"""
    ACTIVE = "active"
    SUSPENDED = "suspended"
    CANCELLED = "cancelled"
    EXPIRED = "expired"


class InsurancePolicyBase(BaseModel):
    coverage_level: CoverageLevelEnum = CoverageLevelEnum.STANDARD
    payment_frequency: str = "monthly"


class InsurancePolicyCreate(InsurancePolicyBase):
    animal_id: int


class PolicyResponse(InsurancePolicyBase):
    id: int
    policy_number: str
    user_id: int
    animal_id: int
    status: PolicyStatusEnum
    base_premium: float
    current_premium: float
    bonus_level: int
    years_no_claims: int
    annual_limit: float
    deductible: float
    reimbursement_rate: float
    start_date: date
    renewal_date: Optional[date] = None

    class Config:
        from_attributes = True


# Claim Schemas
class ClaimStatusEnum(str, Enum):
    """Claim status"""
    SUBMITTED = "submitted"
    PROCESSING = "processing"
    APPROVED = "approved"
    REJECTED = "rejected"
    PAID = "paid"


class ClaimCreate(BaseModel):
    policy_id: int
    incident_date: date
    description: str
    diagnosis: Optional[str] = None
    treatment: Optional[str] = None
    total_cost: float = Field(..., gt=0)


class ClaimResponse(BaseModel):
    id: int
    claim_number: str
    policy_id: int
    animal_id: int
    claim_date: date
    incident_date: date
    description: str
    diagnosis: Optional[str] = None
    total_cost: float
    reimbursement_amount: Optional[float] = None
    status: ClaimStatusEnum
    fraud_score: Optional[float] = None
    created_at: datetime

    class Config:
        from_attributes = True


# Risk Assessment Schemas
class RiskCategory(str, Enum):
    """Risk categories"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class RiskComponentsResponse(BaseModel):
    """Risk components breakdown"""
    genetic: float
    age: float
    weight: float
    medical_history: float
    lifestyle: float
    environment: float


class DiseaseRiskResponse(BaseModel):
    """Disease risk prediction"""
    disease: str
    probability: float
    severity: str
    avg_treatment_cost: float


class RiskAssessmentResponse(BaseModel):
    """Complete risk assessment"""
    global_risk_score: float
    risk_category: RiskCategory
    components: RiskComponentsResponse
    top_risks: List[DiseaseRiskResponse]
    recommendations: List[str]


# Pricing Schemas
class PremiumCalculationResponse(BaseModel):
    """Premium calculation breakdown"""
    base_premium: float
    risk_adjustment: float
    age_adjustment: float
    prevention_bonus: float
    history_malus: float
    coverage_level: CoverageLevelEnum
    coverage_multiplier: float
    subtotal: float
    final_monthly_premium: float
    annual_premium: float
    payment_frequency: str
    risk_category: RiskCategory
    breakdown: Dict[str, float]


# Health Record Schemas
class HealthRecordCreate(BaseModel):
    animal_id: int
    record_type: str
    record_date: date
    veterinarian_name: Optional[str] = None
    clinic_name: Optional[str] = None
    diagnosis: Optional[str] = None
    treatment: Optional[str] = None
    medications_prescribed: Optional[List[Dict[str, Any]]] = None
    notes: Optional[str] = None
    weight_kg: Optional[float] = None


class HealthRecordResponse(HealthRecordCreate):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# Recommendation Schemas
class NutritionRecommendation(BaseModel):
    """Nutrition recommendation"""
    daily_calories: int
    recommended_food_type: str
    portion_size_grams: int
    feeding_frequency: int
    supplements: List[str]
    foods_to_avoid: List[str]


class ExerciseRecommendation(BaseModel):
    """Exercise recommendation"""
    daily_activity_minutes: int
    activity_types: List[str]
    intensity_level: str
    precautions: List[str]


class PreventiveCareRecommendation(BaseModel):
    """Preventive care recommendation"""
    next_checkup_date: date
    vaccinations_due: List[Dict[str, Any]]
    preventive_treatments: List[str]
    monitoring_frequency: str


# Authentication Schemas
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    email: Optional[str] = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str
