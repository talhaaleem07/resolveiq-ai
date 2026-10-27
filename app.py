import os
import json
import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types
from openai import OpenAI
from knowledge import SYSTEM_INSTRUCTION

load_dotenv()

st.set_page_config(
    page_title="ResolveIQ — IT Incident Triage Assistant",
    page_icon="🛡️",
    layout="wide",
)

st.markdown(
    """
    <style>
    .resolveiq-header {
        background: linear-gradient(135deg, #1E3A8A 0%, #2563EB 100%);
        color: white;
        padding: 24px 28px;
        border-radius: 12px;
        margin-bottom: 20px;
    }
    .resolveiq-title {
        font-size: 30px;
        font-weight: 700;
        margin: 0;
        color: #FFFFFF !important;
    }
    .resolveiq-subtitle {
        font-size: 15px;
        color: #E2E8F0 !important;
        margin-top: 6px;
    }
    .step-badge {
        background-color: #2563EB;
        color: white;
        padding: 3px 10px;
        border-radius: 6px;
        font-weight: bold;
        font-size: 13px;
        margin-right: 6px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

def parse_llm_json(raw_text):
    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        lines = cleaned.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].startswith("```"):
            lines = lines[:-1]
        cleaned = "\n".join(lines).strip()
    return json.loads(cleaned)

def call_gemini_api(api_key, incident_text, impact_level):
    client = genai.Client(api_key=api_key)
    user_prompt = f"INCIDENT REPORTED BY USER:\n{incident_text.strip()}\n\nREPORTED BUSINESS IMPACT:\n{impact_level}\n\nPlease analyze this incident against your IT Knowledge Base and return the response in strict JSON."
    
    response = client.models.generate_content(
        model="gemini-3.1-flash-lite",
        contents=user_prompt,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION,
            response_mime_type="application/json",
            temperature=0.2,
        ),
    )
    return parse_llm_json(response.text)

def call_grok_api(api_key, incident_text, impact_level):
    client = OpenAI(api_key=api_key, base_url="https://api.x.ai/v1")
    user_prompt = f"INCIDENT REPORTED BY USER:\n{incident_text.strip()}\n\nREPORTED BUSINESS IMPACT:\n{impact_level}\n\nPlease analyze this incident against your IT Knowledge Base and return the response in strict JSON."
    
    response = client.chat.completions.create(
        model="grok-2-latest",
        messages=[
            {"role": "system", "content": SYSTEM_INSTRUCTION},
            {"role": "user", "content": user_prompt},
        ],
        response_format={"type": "json_object"},
        temperature=0.2,
    )
    return parse_llm_json(response.choices[0].message.content)

with st.sidebar:
    st.markdown("### ⚙️ Engine Settings")
    env_provider = os.getenv("LLM_PROVIDER", "gemini").lower()
    default_index = 0 if env_provider == "gemini" else 1

    selected_provider = st.radio(
        "Select LLM Provider:",
        options=["Google Gemini (Recommended & Free)", "xAI Grok (Alternative)"],
        index=default_index,
    )

    is_gemini = "Gemini" in selected_provider

    if is_gemini:
        current_api_key = os.getenv("GEMINI_API_KEY", "").strip()
        current_model = "gemini-3.1-flash-lite"
        provider_name = "Gemini"
    else:
        current_api_key = os.getenv("XAI_API_KEY", "").strip()
        current_model = "grok-2-latest"
        provider_name = "Grok"

    st.markdown("---")
    st.markdown("### 🔑 Provider Status")
    if current_api_key:
        st.success(f"✅ {provider_name} Key Configured")
        st.caption(f"Active Model: `{current_model}`")
    else:
        st.warning(f"⚠️ {provider_name} API Key Missing")
        st.caption("Add key to `.env` file.")

st.markdown(
    """
    <div class="resolveiq-header">
        <h1 class="resolveiq-title">🛡️ ResolveIQ — IT Incident Triage Assistant</h1>
        <p class="resolveiq-subtitle">Apni IT problem likhein — AI fauran Priority, Causes, Troubleshooting Steps aur Ticket bana kar dega.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.info(
    "📌 **Ye Tool Kya Karta Hai?** "
    "Jab company mein koi website band hoti hai, database disconnect hota hai, ya login issue aata hai — "
    "to ye tool IT engineer ki tarah check karta hai ke masla kitna bada hai (Priority), iski waja kya ho sakti hai (Causes), "
    "aur isay theek karne ke numbered steps deta hai."
)

PRESET_EXAMPLES = {
    "Select an example incident...": "",
    "1. HTTP 500 Error after deployment (Deployment Problem)": (
        "My web application returns HTTP 500 Internal Server Error immediately after deployment to the staging server. "
        "The exact same code runs cleanly on my local laptop without any errors. "
        "The deployment finished 10 minutes ago."
    ),
    "2. Multiple employees locked out of SSO Login (Auth Problem)": (
        "Starting around 9:00 AM today, over 15 customer support agents reported they cannot log into their workstations. "
        "They see 'Invalid credentials or session expired' at the Okta SSO portal. Users have tried refreshing their browsers."
    ),
    "3. Database connection pool exhausted (Database Timeout)": (
        "The checkout service is reporting 'OperationalError: connection pool exhausted' and failing to execute queries. "
        "Database CPU is at 45%, but the active connection count reached the hard maximum of 100 connections. "
        "Users are experiencing checkout timeouts."
    ),
    "4. Out-of-Scope Test: Cooking Recipe (Safety Guardrail Test)": (
        "Can you give me a great recipe for homemade pasta carbonara with eggs, bacon, and parmesan cheese?"
    ),
}

st.markdown("#### <span class='step-badge'>STEP 1</span> Incident Chunein Ya Type Karein", unsafe_allow_html=True)
selected_preset = st.selectbox(
    "Example Incidents (Ready-made options):",
    options=list(PRESET_EXAMPLES.keys()),
    index=1,
)

incident_description = st.text_area(
    "Incident Description (Masla tafseel se likhein):",
    value=PRESET_EXAMPLES.get(selected_preset, ""),
    height=120,
)

st.markdown("#### <span class='step-badge'>STEP 2</span> Kitna Asar Pada Hai? (Business Impact)", unsafe_allow_html=True)
col_impact, col_btn = st.columns([2, 1])

with col_impact:
    business_impact = st.selectbox(
        "Impact Level:",
        options=[
            "Low — Single user impacted",
            "Medium — Multiple users impaired / Workaround exists",
            "High — Critical service degraded / Department blocked",
            "Critical — Total production outage / Active data risk",
        ],
        index=1,
    )

with col_btn:
    st.write("")
    st.write("")
    analyze_button = st.button("🚀 Analyze Incident", use_container_width=True, type="primary")

if analyze_button:
    if not incident_description.strip():
        st.warning("⚠️ Meherbani karke pehle incident description likhein.")
    elif not current_api_key:
        st.error("❌ API Key Missing! `.env` file mein API key enter karein.")
    else:
        with st.spinner("Analyzing incident..."):
            try:
                if is_gemini:
                    result = call_gemini_api(current_api_key, incident_description, business_impact)
                else:
                    result = call_grok_api(current_api_key, incident_description, business_impact)
                st.session_state["last_result"] = result
                st.session_state["last_provider"] = provider_name
            except Exception as e:
                st.error(f"❌ Error: {e}")

if "last_result" in st.session_state:
    data = st.session_state["last_result"]
    provider_used = st.session_state.get("last_provider", "AI")

    st.divider()
    st.markdown(f"### 📊 Triage Analysis Report *(Generated by {provider_used})*")

    summary_text = data.get("summary", "No summary provided.")
    category = data.get("category", "General IT")
    priority = data.get("priority", "Medium").upper()
    priority_reasoning = data.get("priority_reasoning", "Standard triage guidelines applied.")
    possible_causes = data.get("possible_causes", [])
    troubleshooting_steps = data.get("troubleshooting_steps", [])
    escalation = data.get("escalation_recommendation", "Standard desk review.")

    with st.container(border=True):
        col_cat, col_prio = st.columns([1, 1])
        with col_cat:
            st.markdown(f"📂 **Category:** `{category}`")
        with col_prio:
            if "CRITICAL" in priority:
                st.error(f"🔥 **Priority: CRITICAL (P1)**")
            elif "HIGH" in priority:
                st.warning(f"⚠️ **Priority: HIGH (P2)**")
            elif "LOW" in priority:
                st.success(f"🟢 **Priority: LOW (P4)**")
            else:
                st.info(f"🔵 **Priority: MEDIUM (P3)**")

        st.markdown(f"**📌 Khulasa (Summary):** {summary_text}")
        st.caption(f"**Reasoning (Ye Priority Kyun Di?):** {priority_reasoning}")

    col_causes, col_steps = st.columns(2)

    with col_causes:
        with st.container(border=True):
            st.markdown("#### 🔍 Possible Causes (Mumkin Wajohat)")
            if possible_causes:
                for idx, cause in enumerate(possible_causes, 1):
                    st.markdown(f"• **Cause {idx}:** {cause}")
            else:
                st.info("No specific causes identified.")

    with col_steps:
        with st.container(border=True):
            st.markdown("#### 🛠️ Troubleshooting Steps (Theek Karne Ka Tareeqa)")
            if troubleshooting_steps:
                for idx, step in enumerate(troubleshooting_steps, 1):
                    clean_step = step.lstrip("0123456789.:- ")
                    st.markdown(f"**Step {idx}:** {clean_step}")
            else:
                st.info("No immediate steps recommended.")

    with st.container(border=True):
        st.markdown("#### 🚀 Escalation (Kisko Contact Karein?)")
        st.info(f"👉 **Recommendation:** {escalation}")

    with st.container(border=True):
        st.markdown("#### 📋 Copyable Support Ticket")
        ticket_text = data.get("ticket_summary", "")
        if not ticket_text:
            ticket_text = f"Summary: {summary_text}\nCategory: {category}\nPriority: {priority}"
        st.code(ticket_text, language="text")
