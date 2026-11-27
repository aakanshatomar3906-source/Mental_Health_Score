import streamlit as st
import pandas as pd
import requests
import plotly.graph_objects as go
import plotly.express as px

# -----------------------------------------------------------------------------
# Page Config
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="MindCheck Buddy | Student Wellness Predictor",
    page_icon="✨",
    layout="wide"
)

API_URL = "https://mental-health-score-wq99.onrender.com"

# -----------------------------------------------------------------------------
# Clean & Warm Dark UI Styling
# -----------------------------------------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

.stApp {
    background: radial-gradient(circle at top right, #172038 0%, #0b1120 60%, #070b14 100%);
    color: #f8fafc;
    font-family: 'Plus Jakarta Sans', sans-serif;
}

#MainMenu, footer, header {visibility: hidden;}

.hero-card {
    background: linear-gradient(135deg, rgba(30, 41, 59, 0.85) 0%, rgba(15, 23, 42, 0.9) 100%);
    border: 1px solid rgba(56, 189, 248, 0.25);
    border-radius: 18px;
    padding: 1.6rem 2.2rem;
    margin-bottom: 1.5rem;
    box-shadow: 0 12px 30px rgba(0, 0, 0, 0.35);
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.section-card {
    background: rgba(30, 41, 59, 0.55);
    border: 1px solid rgba(148, 163, 184, 0.15);
    border-radius: 16px;
    padding: 1.3rem 1.5rem;
    margin-bottom: 1rem;
}

.score-card {
    background: linear-gradient(145deg, rgba(30, 41, 59, 0.9), rgba(15, 23, 42, 0.95));
    border: 1.5px solid rgba(56, 189, 248, 0.45);
    border-radius: 18px;
    padding: 1.5rem;
    text-align: center;
    box-shadow: 0 15px 35px rgba(0, 0, 0, 0.4);
}

.tip-box {
    background: rgba(56, 189, 248, 0.08);
    border-left: 4px solid #38bdf8;
    padding: 0.85rem 1rem;
    border-radius: 0 10px 10px 0;
    margin-top: 0.7rem;
    font-size: 0.95rem;
    color: #e2e8f0;
}

div.stButton > button {
    border-radius: 12px;
    border: 1px solid rgba(56, 189, 248, 0.35);
    background: rgba(30, 41, 59, 0.8);
    color: #f8fafc;
    font-weight: 600;
    padding: 0.55rem 1rem;
    transition: all 0.2s ease;
}

div.stButton > button:hover {
    border-color: #38bdf8;
    background: rgba(56, 189, 248, 0.15);
    color: #38bdf8;
    transform: translateY(-1px);
}
</style>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# Exact Options Matching main.py
# -----------------------------------------------------------------------------
GENDERS = ['Male', 'Female']
ACADEMIC_LEVELS = ['Undergraduate', 'Graduate', 'High School']
PLATFORMS = [
    'Instagram', 'YouTube', 'TikTok', 'WhatsApp', 'Facebook',
    'Snapchat', 'Twitter', 'LinkedIn', 'WeChat', 'LINE', 'KakaoTalk', 'VKontakte'
]
PURPOSES = ['Entertainment', 'Education', 'Networking', 'News']
STRESS_LEVELS = ['Low', 'Medium', 'High', 'Very High']
COUNTRIES = [
    'India', 'USA', 'UK', 'Canada', 'Australia', 'Germany', 'Mexico', 'Turkey', 'France', 'Other',
    'Japan', 'South Korea', 'Brazil', 'China', 'Spain', 'Italy', 'Netherlands', 'Sweden', 'Switzerland',
    'Singapore', 'UAE', 'Russia', 'Ukraine', 'Poland', 'Argentina', 'Chile', 'South Africa', 'Egypt'
]

# -----------------------------------------------------------------------------
# Relatable Student Presets
# -----------------------------------------------------------------------------
PROFILES = {
    "chill": {
        "age": 22, "gender": "Female", "country": "India", "academic_level": "Graduate",
        "most_used_platform": "LinkedIn", "purpose_of_use": "Education",
        "avg_daily_usage_hours": 2.0, "daily_unlocks": 75, "study_hours": 5.5,
        "physical_activity_hours": 2.2, "sleep_hours_per_night": 8.2, "stress_level": "Low"
    },
    "balanced": {
        "age": 21, "gender": "Male", "country": "India", "academic_level": "Undergraduate",
        "most_used_platform": "Instagram", "purpose_of_use": "Entertainment",
        "avg_daily_usage_hours": 4.2, "daily_unlocks": 145, "study_hours": 3.8,
        "physical_activity_hours": 1.5, "sleep_hours_per_night": 7.0, "stress_level": "Medium"
    },
    "exam_mode": {
        "age": 20, "gender": "Female", "country": "India", "academic_level": "Undergraduate",
        "most_used_platform": "YouTube", "purpose_of_use": "Education",
        "avg_daily_usage_hours": 5.5, "daily_unlocks": 180, "study_hours": 7.2,
        "physical_activity_hours": 0.5, "sleep_hours_per_night": 5.2, "stress_level": "High"
    },
    "night_owl": {
        "age": 19, "gender": "Male", "country": "USA", "academic_level": "High School",
        "most_used_platform": "Instagram", "purpose_of_use": "Entertainment",
        "avg_daily_usage_hours": 7.8, "daily_unlocks": 245, "study_hours": 1.2,
        "physical_activity_hours": 0.4, "sleep_hours_per_night": 4.8, "stress_level": "Very High"
    }
}

if "init" not in st.session_state:
    for k, v in PROFILES["balanced"].items():
        st.session_state[k] = v
    st.session_state["init"] = True

def set_profile(name):
    for k, v in PROFILES[name].items():
        st.session_state[k] = v

def check_backend():
    try:
        r = requests.get(f"{API_URL}/", timeout=1.5, proxies={"http": None, "https": None})
        return r.status_code == 200
    except requests.exceptions.RequestException:
        return False

def predict_score(payload):
    try:
        res = requests.post(
            f"{API_URL}/predict",
            json=payload,
            timeout=3,
            proxies={"http": None, "https": None}
        )
        res.raise_for_status()
        return res.json()["predicted_mental_health_score"], None
    except requests.exceptions.ConnectionError:
        return None, "Backend offline"
    except Exception as e:
        return None, str(e)

@st.cache_data
def load_data():
    try:
        return pd.read_csv("Health.csv")
    except FileNotFoundError:
        return None

def make_gauge(score):
    color = "#22c55e" if score >= 7.0 else ("#f59e0b" if score >= 5.5 else "#ef4444")
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        number={'font': {'size': 50, 'color': '#f8fafc'}, 'suffix': " / 10"},
        gauge={
            'axis': {'range': [0, 10], 'tickcolor': "#94a3b8"},
            'bar': {'color': color, 'thickness': 0.28},
            'bgcolor': "#0f172a",
            'steps': [
                {'range': [0, 5.5], 'color': 'rgba(239, 68, 68, 0.14)'},
                {'range': [5.5, 7.0], 'color': 'rgba(245, 158, 11, 0.14)'},
                {'range': [7.0, 10], 'color': 'rgba(34, 197, 94, 0.14)'}
            ]
        }
    ))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        height=240,
        margin=dict(l=20, r=20, t=20, b=10)
    )
    return fig

# -----------------------------------------------------------------------------
# Friendly Hinglish Header
# -----------------------------------------------------------------------------
api_live = check_backend()
badge = (
    '<span style="background:rgba(34,197,94,0.15); border:1px solid #22c55e; color:#4ade80; padding:6px 14px; border-radius:999px; font-size:0.85rem; font-weight:600;">🟢 API Connected</span>'
    if api_live else
    '<span style="background:rgba(239,68,68,0.15); border:1px solid #ef4444; color:#f87171; padding:6px 14px; border-radius:999px; font-size:0.85rem; font-weight:600;">🔴 API Offline</span>'
)

st.markdown(f"""
<div class="hero-card">
    <div>
        <h2 style="margin:0; color:#f8fafc;">✨ MindCheck Buddy — Tumhara Vibe & Wellness Meter</h2>
        <p style="margin:6px 0 0 0; color:#94a3b8; font-size:1rem;">
            Apna daily routine adjust karo aur dekho screen time, neend aur padhai tumhare mental health score pe kya asar daalte hain!
        </p>
    </div>
    <div>{badge}</div>
</div>
""", unsafe_allow_html=True)

tab1, tab2 = st.tabs(["🎯 Live Vibe Check", "📊 Baaki Students Ka Data"])

# -----------------------------------------------------------------------------
# TAB 1: Live Interactive Predictor
# -----------------------------------------------------------------------------
with tab1:
    st.markdown("##### ⚡ Ek Click Mein Apna Vibe Chuno (Quick Presets):")
    b1, b2, b3, b4 = st.columns(4)
    with b1:
        if st.button("🧘 Chill & Sorted", use_container_width=True):
            set_profile("chill")
            st.rerun()
    with b2:
        if st.button("😎 Normal College Life", use_container_width=True):
            set_profile("balanced")
            st.rerun()
    with b3:
        if st.button("📚 Exam Tension Mode", use_container_width=True):
            set_profile("exam_mode")
            st.rerun()
    with b4:
        if st.button("🦉 Late-Night Scroller", use_container_width=True):
            set_profile("night_owl")
            st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

    col_inputs, col_result = st.columns([1.3, 1], gap="large")

    with col_inputs:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown("#### 👤 Basic Intro")
        c1, c2, c3, c4 = st.columns(4)
        age = c1.number_input("Age (Saal)", 10, 100, key="age")
        gender = c2.selectbox("Gender", GENDERS, key="gender")
        academic_level = c3.selectbox("Padhai Level", ACADEMIC_LEVELS, key="academic_level")
        country = c4.selectbox("Country", COUNTRIES, key="country")
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown("#### 📱 Phone & Social Media Scene")
        d1, d2 = st.columns(2)
        most_used_platform = d1.selectbox("Sabse Zyada Kaunsa App?", PLATFORMS, key="most_used_platform")
        avg_daily_usage_hours = d1.slider("Roz Kitne Ghante Phone? (hrs)", 0.0, 24.0, step=0.1, key="avg_daily_usage_hours")
        purpose_of_use = d2.selectbox("Main Kaam Kya Hota Hai?", PURPOSES, key="purpose_of_use")
        daily_unlocks = d2.slider("Din Mein Kitni Baar Phone Unlock?", 0, 500, step=5, key="daily_unlocks")
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown("#### 🏃 Neend, Padhai Aur Fitness")
        l1, l2 = st.columns(2)
        sleep_hours_per_night = l1.slider("Raat Ki Neend (hrs)", 0.0, 24.0, step=0.1, key="sleep_hours_per_night")
        physical_activity_hours = l1.slider("Workout / Walk (hrs)", 0.0, 24.0, step=0.1, key="physical_activity_hours")
        study_hours = l2.slider("Focused Padhai (hrs)", 0.0, 24.0, step=0.1, key="study_hours")
        stress_level = l2.select_slider("Abhi Kitna Stress Hai?", options=STRESS_LEVELS, key="stress_level")
        st.markdown('</div>', unsafe_allow_html=True)

    with col_result:
        payload = {
            "age": int(age),
            "gender": gender,
            "country": country,
            "academic_level": academic_level,
            "most_used_platform": most_used_platform,
            "purpose_of_use": purpose_of_use,
            "avg_daily_usage_hours": float(avg_daily_usage_hours),
            "daily_unlocks": int(daily_unlocks),
            "study_hours": float(study_hours),
            "physical_activity_hours": float(physical_activity_hours),
            "sleep_hours_per_night": float(sleep_hours_per_night),
            "stress_level": stress_level
        }

        score, err = predict_score(payload)

        if err == "Backend offline":
            st.error("⚠️ FastAPI server band hai! Dusre terminal mein ye chalao:\n`.\.venv\Scripts\python.exe -m uvicorn main:app --port 8000 --reload`")
        elif err:
            st.error(f"Kuch gadbad ho gayi: {err}")
        else:
            st.markdown('<div class="score-card">', unsafe_allow_html=True)
            st.markdown("#### Tumhara Mental Health Score")
            st.plotly_chart(make_gauge(score), use_container_width=True)

            if score >= 7.0:
                st.success("🌟 **Ekdum Solid Balance!** Neend, fitness aur screen time ka combo bilkul mast chal raha hai.")
                tip = "Bas isi routine ko maintain rakho—tumhara focus aur energy dono top-notch hain!"
            elif score >= 5.5:
                st.warning("🙂 **Theek-Thaak Chal Raha Hai:** Score bura nahi hai, par thoda screen time kam karke aur better ho sakta hai.")
                tip = f"**{most_used_platform}** pe thoda break lo aur raat ko 30-45 mins jaldi sone ka try karo."
            else:
                st.error("🫂 **Thoda Break Banta Hai Yaar!** Zyada screen time aur kam neend se brain thak raha hai.")
                tip = f"Din mein **{daily_unlocks} unlocks** kaafi high hain. Aaj raat phone side rakh kar 7-8 ghante ki achhi neend lo!"

            st.markdown(f'<div class="tip-box">💡 <b>Dost Ki Salah:</b> {tip}</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

            # Interactive What-If Mini Simulator
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            st.markdown("#### 🔄 Chalo Ek Chhota Experiment Karein")
            extra_sleep = st.slider(
                "Agar tum aaj se itne ghante zyada socho & phone kam chalao:",
                min_value=0.0, max_value=3.0, value=1.5, step=0.5,
                format="+%.1f hrs"
            )

            sim_payload = payload.copy()
            sim_payload["sleep_hours_per_night"] = min(24.0, payload["sleep_hours_per_night"] + extra_sleep)
            sim_payload["avg_daily_usage_hours"] = max(0.0, payload["avg_daily_usage_hours"] - extra_sleep)

            new_score, _ = predict_score(sim_payload)
            if new_score is not None:
                delta = round(new_score - score, 2)
                st.metric(
                    label="Naya Score Ban Sakta Hai",
                    value=f"{new_score:.2f} / 10",
                    delta=f"{delta:+.2f} points boost"
                )
            st.markdown('</div>', unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# TAB 2: Dataset Explorer
# -----------------------------------------------------------------------------
with tab2:
    df = load_data()
    if df is not None:
        st.markdown("#### 📈 5,000 Students Ka Reality Check")
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Total Students", f"{len(df):,}")
        m2.metric("Average Score", f"{df['Mental_Health_Score'].mean():.2f} / 10")
        m3.metric("Avg Screen Time", f"{df['Avg_Daily_Usage_Hours'].mean():.2f} hrs")
        m4.metric("Avg Neend", f"{df['Sleep_Hours_Per_Night'].mean():.2f} hrs")

        st.markdown("<br>", unsafe_allow_html=True)
        c1, c2 = st.columns(2, gap="large")
        with c1:
            fig1 = px.box(
                df, x="Stress_Level", y="Mental_Health_Score",
                category_orders={"Stress_Level": STRESS_LEVELS},
                color="Stress_Level",
                color_discrete_sequence=["#22c55e", "#38bdf8", "#f59e0b", "#ef4444"],
                title="Stress Level vs. Mental Health Score"
            )
            fig1.update_layout(paper_bgcolor="rgba(30,41,59,0.55)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color="#f8fafc"), showlegend=False)
            st.plotly_chart(fig1, use_container_width=True)

        with c2:
            fig2 = px.scatter(
                df.sample(min(1000, len(df)), random_state=42),
                x="Avg_Daily_Usage_Hours", y="Mental_Health_Score",
                color="Stress_Level",
                category_orders={"Stress_Level": STRESS_LEVELS},
                color_discrete_sequence=["#22c55e", "#38bdf8", "#f59e0b", "#ef4444"],
                title="Kitna Phone Chalane Se Score Girta Hai?"
            )
            fig2.update_layout(paper_bgcolor="rgba(30,41,59,0.55)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color="#f8fafc"))
            st.plotly_chart(fig2, use_container_width=True)
    else:
        st.info("`Health.csv` ko same folder mein rakhoge toh yahan baaki students ke charts bhi dikhenge!")