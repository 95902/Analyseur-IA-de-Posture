"""
SQLAlchemy Database Models
"""

from sqlalchemy import (
    Column, Integer, String, Float, Boolean, DateTime,
    ForeignKey, JSON, Text, Date, Enum
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime, date
from .database import Base
import enum


class UserRole(str, enum.Enum):
    """User roles"""
    CUSTOMER = "customer"
    VET = "vet"
    ADMIN = "admin"
    SUPPORT = "support"


class AnimalSpecies(str, enum.Enum):
    """Animal species"""
    DOG = "dog"
    CAT = "cat"


class GenderType(str, enum.Enum):
    """Gender types"""
    MALE = "male"
    FEMALE = "female"


class User(Base):
    """User model"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255))
    phone = Column(String(50))
    role = Column(Enum(UserRole), default=UserRole.CUSTOMER)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    animals = relationship("Animal", back_populates="owner", cascade="all, delete-orphan")
    policies = relationship("InsurancePolicy", back_populates="user", cascade="all, delete-orphan")


class Animal(Base):
    """Animal profile model"""
    __tablename__ = "animals"

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Basic info
    name = Column(String(100), nullable=False)
    species = Column(Enum(AnimalSpecies), nullable=False)
    breed = Column(String(100), nullable=False)
    birth_date = Column(Date, nullable=False)
    gender = Column(Enum(GenderType), nullable=False)
    neutered = Column(Boolean, default=False)
    weight_kg = Column(Float, nullable=False)
    microchip_id = Column(String(50), unique=True)

    # Health info
    blood_type = Column(String(10))
    allergies = Column(JSON, default=list)  # List of allergies
    chronic_conditions = Column(JSON, default=list)  # List of conditions
    medications = Column(JSON, default=list)  # List of current medications

    # History
    vaccinations = Column(JSON, default=list)  # List of vaccination records
    surgeries = Column(JSON, default=list)  # List of surgeries
    veterinary_visits = Column(JSON, default=list)  # List of vet visits

    # Behavior
    activity_level = Column(String(20))  # 'low', 'medium', 'high'
    temperament = Column(String(50))
    diet_type = Column(String(50))

    # IoT
    wearable_device_id = Column(String(100), unique=True)

    # Risk assessment (cached)
    last_risk_score = Column(Float)
    last_risk_assessment = Column(JSON)
    last_risk_updated = Column(DateTime)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    owner = relationship("User", back_populates="animals")
    policies = relationship("InsurancePolicy", back_populates="animal", cascade="all, delete-orphan")
    claims = relationship("Claim", back_populates="animal", cascade="all, delete-orphan")
    health_records = relationship("HealthRecord", back_populates="animal", cascade="all, delete-orphan")
    iot_data = relationship("IoTData", back_populates="animal", cascade="all, delete-orphan")


class InsurancePolicy(Base):
    """Insurance policy model"""
    __tablename__ = "insurance_policies"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    animal_id = Column(Integer, ForeignKey("animals.id"), nullable=False)

    # Policy details
    policy_number = Column(String(50), unique=True, nullable=False)
    coverage_level = Column(String(20))  # 'basic', 'standard', 'premium', 'elite'
    status = Column(String(20))  # 'active', 'suspended', 'cancelled', 'expired'

    # Pricing
    base_premium = Column(Float, nullable=False)
    risk_adjustment = Column(Float, default=0.0)
    current_premium = Column(Float, nullable=False)
    payment_frequency = Column(String(20))  # 'monthly', 'quarterly', 'annual'

    # Bonus/Malus
    bonus_level = Column(Integer, default=0)  # 0-4
    years_no_claims = Column(Integer, default=0)

    # Coverage
    annual_limit = Column(Float)  # Max reimbursement per year
    deductible = Column(Float)  # Franchise
    reimbursement_rate = Column(Float)  # 70%, 80%, 90%, 100%

    # Dates
    start_date = Column(Date, nullable=False)
    end_date = Column(Date)
    renewal_date = Column(Date)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="policies")
    animal = relationship("Animal", back_populates="policies")
    claims = relationship("Claim", back_populates="policy", cascade="all, delete-orphan")


class Claim(Base):
    """Insurance claim model"""
    __tablename__ = "claims"

    id = Column(Integer, primary_key=True, index=True)
    policy_id = Column(Integer, ForeignKey("insurance_policies.id"), nullable=False)
    animal_id = Column(Integer, ForeignKey("animals.id"), nullable=False)

    # Claim details
    claim_number = Column(String(50), unique=True, nullable=False)
    claim_date = Column(Date, nullable=False)
    incident_date = Column(Date, nullable=False)
    description = Column(Text)
    diagnosis = Column(String(255))
    treatment = Column(Text)

    # Financial
    total_cost = Column(Float, nullable=False)
    reimbursement_amount = Column(Float)
    deductible_applied = Column(Float)

    # Status
    status = Column(String(20))  # 'submitted', 'processing', 'approved', 'rejected', 'paid'
    fraud_score = Column(Float)  # 0-100
    fraud_flags = Column(JSON, default=list)

    # Documents
    invoice_path = Column(String(255))
    invoice_data = Column(JSON)  # OCR extracted data
    supporting_documents = Column(JSON, default=list)

    # Processing
    processed_by = Column(Integer, ForeignKey("users.id"))
    processed_at = Column(DateTime)
    rejection_reason = Column(Text)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    policy = relationship("InsurancePolicy", back_populates="claims")
    animal = relationship("Animal", back_populates="claims")


class HealthRecord(Base):
    """Health record model - veterinary visits, diagnostics, etc."""
    __tablename__ = "health_records"

    id = Column(Integer, primary_key=True, index=True)
    animal_id = Column(Integer, ForeignKey("animals.id"), nullable=False)

    record_type = Column(String(50))  # 'visit', 'vaccination', 'surgery', 'diagnostic'
    record_date = Column(Date, nullable=False)

    # Visit details
    veterinarian_name = Column(String(255))
    clinic_name = Column(String(255))

    # Medical details
    diagnosis = Column(Text)
    treatment = Column(Text)
    medications_prescribed = Column(JSON)
    notes = Column(Text)

    # Measurements
    weight_kg = Column(Float)
    temperature_c = Column(Float)
    heart_rate = Column(Integer)

    # Documents
    documents = Column(JSON, default=list)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    animal = relationship("Animal", back_populates="health_records")


class IoTData(Base):
    """IoT device data - activity, sleep, weight tracking"""
    __tablename__ = "iot_data"

    id = Column(Integer, primary_key=True, index=True)
    animal_id = Column(Integer, ForeignKey("animals.id"), nullable=False)
    device_id = Column(String(100), nullable=False)

    # Data type
    data_type = Column(String(50))  # 'activity', 'sleep', 'weight', 'heart_rate'
    timestamp = Column(DateTime(timezone=True), nullable=False)

    # Activity data
    steps = Column(Integer)
    distance_km = Column(Float)
    active_minutes = Column(Integer)
    calories_burned = Column(Float)

    # Sleep data
    sleep_duration_minutes = Column(Integer)
    sleep_quality_score = Column(Float)

    # Health metrics
    weight_kg = Column(Float)
    heart_rate_bpm = Column(Integer)

    # Raw data
    raw_data = Column(JSON)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    animal = relationship("Animal", back_populates="iot_data")


class Notification(Base):
    """Notification model"""
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Notification details
    notification_type = Column(String(50))  # 'vaccination', 'checkup', 'claim', 'alert'
    title = Column(String(255), nullable=False)
    message = Column(Text, nullable=False)
    priority = Column(String(20))  # 'low', 'medium', 'high', 'urgent'

    # Status
    is_read = Column(Boolean, default=False)
    sent_at = Column(DateTime(timezone=True))
    read_at = Column(DateTime)

    # Channels
    email_sent = Column(Boolean, default=False)
    sms_sent = Column(Boolean, default=False)
    push_sent = Column(Boolean, default=False)

    # Metadata
    metadata = Column(JSON)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
