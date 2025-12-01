import streamlit as st
import os
import requests
import json

# --- Page Configuration ---
st.set_page_config(
    page_title="Autonomous QA Agent",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Custom CSS for Rich Aesthetics ---
st.markdown("""
    <style>
    /* Main Background and Text */
    .stApp {
        background-color: #0e1117;
        color: #fafafa;
    }
    
    /* Headers */
    h1, h2, h3 {
        font-family: 'Outfit', sans-serif;
        font-weight: 600;
        background: -webkit-linear-gradient(45deg, #6366f1, #a855f7);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    /* Buttons */
    .stButton>button {
        background: linear-gradient(90deg, #6366f1 0%, #8b5cf6 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1rem;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(99, 102, 241, 0.4);
    }
    
    /* Inputs */
    .stTextInput>div>div>input {
        background-color: #1e293b;
        color: white;
        border: 1px solid #334155;
        border-radius: 8px;
    }
    
    /* Cards/Containers */
    .css-1r6slb0 {
        background-color: #1e293b;
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 1.5rem;
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #0f172a;
        border-right: 1px solid #1e293b;
    }
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        background-color: transparent;
        border-radius: 4px;
        color: #94a3b8;
        font-weight: 600;
    }
    .stTabs [aria-selected="true"] {
        background-color: rgba(99, 102, 241, 0.1);
        color: #818cf8;
    }
    </style>
    """, unsafe_allow_html=True)

# --- API Configuration ---
API_URL = "http://localhost:8000"

# --- State Management ---
if "generated_plan" not in st.session_state:
    st.session_state.generated_plan = ""

# --- Sidebar ---
with st.sidebar:
    st.title("⚙️ Configuration")
    
    # Check if API is reachable
    try:
        health = requests.get(f"{API_URL}/health")
        if health.status_code == 200:
            st.success("Backend: Online")
        else:
            st.error("Backend: Offline")
    except:
        st.error("Backend: Offline")
    
    st.divider()
    st.info("Ensure the FastAPI backend is running on port 8000.")
    
    if st.button("Clear Knowledge Base"):
        try:
            res = requests.post(f"{API_URL}/clear")
            st.success(res.json().get("message"))
        except Exception as e:
            st.error(f"API Error: {e}")

# --- Main Content ---
st.title("🤖 Autonomous QA Agent")
st.markdown("### AI-Powered Test Generation & Automation")

tab1, tab2, tab3 = st.tabs(["📂 Ingestion", "📝 Test Planning", "💻 Script Gen"])

# --- Tab 1: Ingestion ---
with tab1:
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("1. Knowledge Base")
        uploaded_docs = st.file_uploader(
            "Upload Requirements (PDF, MD, TXT)", 
            accept_multiple_files=True,
            type=['pdf', 'md', 'txt', 'json']
        )
        
        if st.button("Build Knowledge Base", type="primary"):
            if uploaded_docs:
                with st.spinner("Uploading and processing documents..."):
                    files = [('files', (file.name, file.getvalue(), file.type)) for file in uploaded_docs]
                    try:
                        res = requests.post(f"{API_URL}/ingest", files=files)
                        if res.status_code == 200:
                            st.success(res.json().get("message"))
                        else:
                            st.error(f"Error: {res.text}")
                    except Exception as e:
                        st.error(f"Connection Error: {e}")
            else:
                st.warning("Please upload documents first.")

    with col2:
        st.subheader("2. Target Application")
        uploaded_html = st.file_uploader("Upload Target HTML", type=['html'])
        
        if uploaded_html:
            with st.spinner("Uploading target..."):
                try:
                    files = {'file': (uploaded_html.name, uploaded_html.getvalue(), "text/html")}
                    res = requests.post(f"{API_URL}/target", files=files)
                    if res.status_code == 200:
                        st.success(res.json().get("message"))
                        with st.expander("Preview HTML Source"):
                            st.code(uploaded_html.getvalue().decode("utf-8")[:500] + "...", language="html")
                    else:
                        st.error(f"Error: {res.text}")
                except Exception as e:
                    st.error(f"Connection Error: {e}")

# --- Tab 2: Test Planning ---
with tab2:
    st.subheader("Generate Test Cases")
    
    test_query = st.text_area(
        "Describe what you want to test", 
        placeholder="e.g., Generate negative test cases for the discount code functionality based on the product specs.",
        height=100
    )
    
    if st.button("Generate Test Plan"):
        if not test_query:
            st.warning("Please enter a query.")
        else:
            with st.spinner("Analyzing requirements and generating tests..."):
                try:
                    res = requests.post(f"{API_URL}/plan", json={"query": test_query})
                    if res.status_code == 200:
                        plan = res.json().get("plan")
                        st.session_state.generated_plan = plan
                        st.markdown(plan)
                    else:
                        st.error(f"Error: {res.text}")
                except Exception as e:
                    st.error(f"Connection Error: {e}")

# --- Tab 3: Script Gen ---
with tab3:
    st.subheader("Generate Selenium Scripts")
    
    col_a, col_b = st.columns([1, 1])
    
    with col_a:
        st.markdown("#### Input Test Case")
        test_case_input = st.text_area(
            "Paste a specific test case here",
            value=st.session_state.generated_plan if st.session_state.generated_plan else "",
            height=300
        )
    
    with col_b:
        st.markdown("#### Generated Script")
        if st.button("Generate Script"):
            if not test_case_input:
                st.warning("Please provide a test case.")
            else:
                with st.spinner("Writing code..."):
                    try:
                        res = requests.post(f"{API_URL}/script", json={"test_case": test_case_input})
                        if res.status_code == 200:
                            script = res.json().get("script")
                            st.code(script, language="python")
                        else:
                            st.error(f"Error: {res.text}")
                    except Exception as e:
                        st.error(f"Connection Error: {e}")

st.markdown("---")
st.caption("Powered by LangChain, OpenAI, FastAPI, and Streamlit")
