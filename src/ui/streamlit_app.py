"""
Streamlit Main Application - IA Vet Advisor
"""

import streamlit as st
from datetime import date

# Page config
st.set_page_config(
    page_title="IA Vet Advisor",
    page_icon="🐕",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1E88E5;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    </style>
""", unsafe_allow_html=True)


def main():
    """Main application"""

    # Sidebar
    with st.sidebar:
        st.image("https://via.placeholder.com/150x150?text=IA+Vet", width=150)
        st.title("IA Vet Advisor")
        st.markdown("---")

        # Navigation
        page = st.radio(
            "Navigation",
            ["🏠 Home", "🐾 My Pets", "📊 Health Dashboard", "💰 Insurance", "📋 Claims", "💊 Recommendations"]
        )

        st.markdown("---")
        st.caption("Version 1.0.0")

    # Main content
    if "Home" in page:
        show_home_page()
    elif "My Pets" in page:
        show_my_pets_page()
    elif "Health Dashboard" in page:
        show_health_dashboard()
    elif "Insurance" in page:
        show_insurance_page()
    elif "Claims" in page:
        show_claims_page()
    elif "Recommendations" in page:
        show_recommendations_page()


def show_home_page():
    """Home page"""
    st.markdown('<div class="main-header">🐕 Welcome to IA Vet Advisor</div>', unsafe_allow_html=True)

    st.write("""
    ### AI-Powered Pet Insurance Platform

    Protect your pet with intelligent, personalized insurance powered by AI.

    **Features:**
    - 🧬 **Genetic Risk Assessment** - Breed-specific health predictions
    - 💰 **Dynamic Pricing** - Pay based on actual risk, not averages
    - 🏥 **Preventive Care Rewards** - Get discounts for keeping your pet healthy
    - ⚡ **Fast Claims** - 24-48h reimbursement with AI-powered processing
    - 📱 **IoT Integration** - Connect wearables for activity tracking
    """)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Coverage Plans", "4", help="From Basic to Elite")

    with col2:
        st.metric("Avg. Monthly Premium", "€25", delta="-20% vs market")

    with col3:
        st.metric("Claim Processing", "24-48h", delta="-90% vs industry")

    st.markdown("---")

    st.subheader("📊 How It Works")

    tab1, tab2, tab3, tab4 = st.tabs(["1. Add Pet", "2. Get Quote", "3. Stay Healthy", "4. File Claims"])

    with tab1:
        st.write("Create a complete profile for your pet with breed, age, health history.")

    with tab2:
        st.write("Get personalized quote based on AI risk assessment.")

    with tab3:
        st.write("Follow recommendations, earn bonuses, reduce premiums.")

    with tab4:
        st.write("Upload invoice, AI processes it, get reimbursed in 24-48h.")


def show_my_pets_page():
    """My pets page"""
    st.title("🐾 My Pets")

    # Add new pet button
    if st.button("➕ Add New Pet"):
        st.session_state.show_add_pet_form = True

    # Sample pet card
    st.subheader("Your Pets")

    col1, col2 = st.columns(2)

    with col1:
        with st.container():
            st.markdown("### 🐕 Max")
            st.write("**Breed:** Labrador Retriever")
            st.write("**Age:** 5 years")
            st.write("**Weight:** 32 kg")

            risk_score = 35
            st.progress(risk_score / 100)
            st.caption(f"Risk Score: {risk_score}/100 (Low)")

            if st.button("View Details", key="max"):
                st.info("Pet details would show here")

    with col2:
        st.info("Add your first pet to get started!")


def show_health_dashboard():
    """Health dashboard"""
    st.title("📊 Health Dashboard")

    st.write("Coming soon - Comprehensive health metrics and trends")


def show_insurance_page():
    """Insurance page"""
    st.title("💰 Insurance Plans")

    st.write("### Get Personalized Quote")

    st.write("Coming soon - Interactive quote calculator")


def show_claims_page():
    """Claims page"""
    st.title("📋 Claims")

    st.write("### File New Claim")

    uploaded_file = st.file_uploader("Upload Veterinary Invoice", type=['pdf', 'png', 'jpg'])

    if uploaded_file:
        st.success("File uploaded! Processing with AI OCR...")


def show_recommendations_page():
    """Recommendations page"""
    st.title("💊 Personalized Recommendations")

    st.write("Coming soon - Nutrition, exercise, and preventive care recommendations")


if __name__ == "__main__":
    main()
