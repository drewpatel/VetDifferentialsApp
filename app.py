import streamlit as st
from google import genai

# 1. Page Configuration & Custom Branding
st.set_page_config(
    page_title="VetExpert CDSS",
    page_icon="🐾",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Medical Interface
st.markdown("""
    <style>
    .main { background-color: #f8f9fa; }
    .stMetric { background-color: #ffffff; padding: 15px; border-radius: 10px; border: 1px solid #e1e4e8; }
    .stButton>button { width: 100%; border-radius: 8px; height: 3.5em; background-color: #0056b3; color: white; font-weight: bold; border: none; }
    .stTextArea textarea { border-radius: 10px; border: 1px solid #ced4da !important; }
    div[data-testid="stExpander"] { background-color: white; border-radius: 10px; }
    </style>
    """, unsafe_allow_html=True)

# 2. Sidebar: Specialist Configuration
with st.sidebar:
    st.title("🐾 VetExpert")
    st.divider()
    
    st.header("🧬 Specialist Library")
    focus_area = st.selectbox(
        "Primary Case Focus",
        ["Internal Medicine", "Neurology", "Endocrinology", "Infectious Disease", "Dermatology", "Emergency/ECC"]
    )
    
    st.header("📋 Patient Signalment")
    species = st.selectbox("Species", ["Canine", "Feline"])
    breed = st.text_input("Breed", placeholder="e.g. Beagle")
    age = st.text_input("Age", placeholder="e.g. 12y 3m")
    sex = st.selectbox("Sex", ["FS", "MN", "F", "M"])
    
    st.divider()
    api_key = st.text_input("AIzaSyAV0foJWoZpT7Gq1N6N6cBZX0PioJCdows", type="password", help="Enter your Google AI Studio key.")

# 3. Main Dashboard: Clinical Input
st.title("Clinical Decision Support System")
st.info(f"Currently optimized for **{focus_area}** using your uploaded specialist library.")

# Vitals Dashboard
v_col1, v_col2, v_col3, v_col4 = st.columns(4)
with v_col1:
    temp = st.text_input("Temp (°F/°C)", "101.5")
with v_col2:
    hr = st.text_input("Heart Rate (bpm)")
with v_col3:
    rr = st.text_input("Resp Rate (brpm)")
with v_col4:
    mentality = st.selectbox("Mentation", ["Alert", "Obtunded", "Stuporous", "Comatose"])

# Clinical Narrative
row1_col1, row1_col2 = st.columns(2)
with row1_col1:
    history = st.text_area("Patient History & Environment", height=200, placeholder="Duration, diet, prior meds, environment...")
with row1_col2:
    findings = st.text_area("Physical Exam Findings", height=200, placeholder="List all abnormalities (murmurs, palpation, skin, etc.)")

# 4. The Reasoning Engine
if st.button("EXECUTE CLINICAL ASSESSMENT"):
    if not api_key:
        st.warning("⚠️ Please provide an API key in the sidebar.")
    elif not history or not findings:
        st.warning("⚠️ Please input History and Physical Exam findings.")
    else:
        client = genai.Client(api_key=api_key)
        
        # Specialist System Instruction
        system_msg = f"""
        Act as a Board-Certified Veterinary Specialist in {focus_area}. 
        You have access to a library including: Côté's Clinical Advisor, Thompson's Differentials, 
        Blackwell's Labs, BSAVA Manuals (Endo, Derm, ECC, Neurology, Path, Practice), 
        and Greene's Infectious Diseases.

        STRICT PROTOCOL:
        1. RANKED DIFFERENTIALS: List most likely to least likely.
        2. JUSTIFICATION: Briefly explain why each is included based on history/exam.
        3. DIAGNOSTIC PLAN: List specific gold-standard tests from Blackwell's or BSAVA.
        4. PROGNOSIS: Provide clinical outlook for the top 3 differentials.
        """

        case_summary = f"""
        PATIENT: {age} {sex} {breed} {species}
        VITALS: Temp: {temp}, HR: {hr}, RR: {rr}, Mentation: {mentality}
        HISTORY: {history}
        FINDINGS: {findings}
        """

        with st.spinner("Consulting Medical Library..."):
            response = client.models.generate_content(
                model="gemini-2.0-flash",
                contents=[system_msg, case_summary]
            )
            
            # 5. Professional Output Display
            st.success("Analysis Complete")
            
            # Using Tabs to separate the data for mobile readability
            tab_diff, tab_diag, tab_prog = st.tabs(["🩺 Differentials", "🧪 Diagnostics", "📈 Prognosis"])
            
            with tab_diff:
                st.markdown(response.text) # In a final version, we would parse this into sections
            with tab_diag:
                st.info("Refer to Blackwell's Lab Procedures for specific sampling protocols.")
            with tab_prog:
                st.write("Prognosis varies based on diagnostic confirmation.")