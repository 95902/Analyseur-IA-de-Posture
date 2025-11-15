# 🐕 IA Vet Advisor - AI-Powered Pet Insurance Platform

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Python](https://img.shields.io/badge/python-3.11+-green)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109-teal)
![License](https://img.shields.io/badge/license-MIT-orange)

## 🎯 Overview

**IA Vet Advisor** is an intelligent pet insurance platform that uses AI to provide personalized, risk-based insurance coverage with predictive health analysis.

### Key Features

- 🧬 **Genetic Risk Assessment** - Breed-specific health predictions
- 💰 **Dynamic Pricing** - Personalized premiums based on actual risk
- 🏥 **Preventive Care Rewards** - Up to 20% discounts for healthy behaviors
- ⚡ **Fast Claims Processing** - 24-48h reimbursement with AI-powered OCR
- 📱 **IoT Integration** - Activity tracking with wearable devices
- 📊 **Health Analytics** - Comprehensive dashboards and insights

## 🚀 Quick Start

### Installation

\`\`\`bash
# Clone repository
git clone <repository-url>
cd Analyseur-IA-de-Posture

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Setup environment
cp .env.example .env

# Initialize database
python scripts/init_database.py
\`\`\`

### Run Application

\`\`\`bash
# Start API server
uvicorn src.api.main:app --reload --port 8000

# Start Streamlit UI (separate terminal)
streamlit run src/ui/streamlit_app.py
\`\`\`

## 💼 Business Model

### Pricing Tiers

- **Basic**: €15-20/month - 70% coverage, €200 deductible
- **Standard**: €20-30/month - 80% coverage, €150 deductible
- **Premium**: €30-40/month - 90% coverage, €100 deductible
- **Elite**: €40-50/month - 100% coverage, €50 deductible

### Market Opportunity

- Only 6% of pets insured in France vs 25% UK, 50% Sweden
- €50B+ global pet insurance market
- Growing demand for tech-driven solutions

## 📊 Technical Architecture

### Backend Stack

- **FastAPI** - Modern async API framework
- **SQLAlchemy** - ORM with PostgreSQL/SQLite
- **Pydantic** - Data validation
- **JWT** - Authentication

### Machine Learning

- **scikit-learn** - Core ML models
- **XGBoost/LightGBM** - Advanced predictions
- **pandas/numpy** - Data processing

### OCR & Vision

- **Tesseract** - Invoice text extraction
- **OpenCV** - Image processing
- **pytesseract** - Python interface

### Frontend

- **Streamlit** - Interactive web UI
- **Plotly** - Interactive visualizations

## 🏗️ Project Structure

\`\`\`
ia-vet-advisor/
├── src/
│   ├── core/              # Database models, schemas
│   ├── auth/              # Authentication, JWT
│   ├── animals/           # Animal profile management
│   ├── risk_assessment/   # AI risk calculation
│   ├── pricing/           # Dynamic pricing engine
│   ├── recommendations/   # Health recommendations
│   ├── claims/            # Claims & OCR processing
│   ├── api/               # FastAPI routes
│   └── ui/                # Streamlit interface
├── data/
│   ├── breeds/            # Breed database (JSON)
│   └── ml_models/         # Trained ML models
├── scripts/               # Initialization scripts
└── requirements.txt
\`\`\`

## 📖 API Documentation

Access interactive API docs at:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 🧪 Testing

\`\`\`bash
pytest tests/
pytest --cov=src --cov-report=html
\`\`\`

## 📄 License

MIT License

## 👥 Team & Contact

- Email: contact@iavetadvisor.com
- Support: support@iavetadvisor.com

---

**Built with ❤️ for pets and their owners** 🐕 🐈
