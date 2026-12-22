import streamlit as st
import pandas as pd
import os
from datetime import datetime, date, timedelta
from groq import Groq

# ---------- PAGE SETUP ----------
st.set_page_config(page_title="MediTrack - AI Medicine Assistant", page_icon="💊", layout="wide")

st.markdown("""
<style>
.main {background-color: #f8fbff;}
.stButton>button {background-color:#0E7C7B; color:white; border-radius:10px; height:45px; width:100%; font-weight:bold;}
.card {background:white; padding:20px; border-radius:15px; box-shadow:0 2px 10px rgba(0,0,0,0.08); text-align:center;}
</style>
""", unsafe_allow_html=True)

# ---------- GROQ SETUP - SAFE ----------
# In Streamlit Cloud: Settings -> Secrets -> GROQ_API_KEY = "your_new_key"
# Locally: create .streamlit/secrets.toml
try:
    GROQ_KEY = st.secrets["GROQ_API_KEY"]
except:
    GROQ_KEY = os.getenv("GROQ_API_KEY", "")

client = Groq(api_key=GROQ_KEY) if GROQ_KEY else None

# MODELS - WORKING ON GROQ 2026
SMART_MODEL = "openai/gpt-oss-120b"  # For Explainer + Interaction - 120B Reasoning
FAST_MODEL = "openai/gpt-oss-20b"    # For Fast Chat

def ask_ai(prompt, model=SMART_MODEL, temp=0.3):
    if not client:
        return "⚠️ Groq API Key missing. Add in Secrets."
    try:
        res = client.chat.completions.create(
            model=model,
            messages=[
                {"role":"system","content":"You are MediTrack AI, a friendly medical assistant. Explain in simple English + easy Urdu words. Always add disclaimer: This is for information only, consult doctor. Never give final diagnosis. Be short, clear, use bullet points."},
                {"role":"user","content":prompt}
            ],
            temperature=temp,
            max_tokens=800
        )
        return res.choices[0].message.content
    except Exception as e:
        return f"Error: {e}"

# ---------- DATABASE - CSV ----------
FILE = "medicines.csv"
COLS = ["Medicine Name","Active Ingredient","Strength","Form","Quantity","Expiry Date","Low Stock","Time","Notes"]
if not os.path.exists(FILE):
    pd.DataFrame(columns=COLS).to_csv(FILE, index=False)

def load_data():
    return pd.read_csv(FILE)
def save_data(df):
    df.to_csv(FILE, index=False)

if "df" not in st.session_state:
    st.session_state.df = load_data()

# ---------- SIDEBAR ----------
st.sidebar.title("💊 MediTrack")
st.sidebar.write("AI Medicine Assistant")
menu = st.sidebar.radio("Go to:", ["🏠 Dashboard","💊 My Medicines","🤖 AI Medicine Explainer","⚠️ Drug Interaction Checker","⏰ Reminders","💬 AI Health Chat"])
st.sidebar.divider()
st.sidebar.info("Models Used:\n• GPT-OSS 120B - Smart\n• GPT-OSS 20B - Fast\n• Groq LPU - Super Fast")
st.sidebar.caption("Made for University Project Exhibition")

# ---------- HEADER ----------
st.title("💊 MediTrack - AI Medicine Assistant")
st.write("Manage medicines smartly | Understand in simple language | Stay safe")
st.divider()

# ---------- 1. DASHBOARD ----------
if menu == "🏠 Dashboard":
    df = st.session_state.df
    c1,c2,c3,c4 = st.columns(4)
    total = len(df)
    low = len(df[df['Quantity'].astype(str).str.isnumeric() & (pd.to_numeric(df['Quantity'], errors='coerce') <= pd.to_numeric(df['Low Stock'], errors='coerce'))]) if total>0 else 0
    # Expiring in 30 days
    expiring = 0
    if total>0:
        try:
            df['Expiry Date'] = pd.to_datetime(df['Expiry Date'], errors='coerce')
            expiring = len(df[df['Expiry Date'] <= datetime.now()+timedelta(days=30)])
        except: pass
    with c1: st.markdown(f"<div class='card'><h2>{total}</h2><p>Total Medicines</p></div>", unsafe_allow_html=True)
    with c2: st.markdown(f"<div class='card'><h2>🔴 {low}</h2><p>Low Stock</p></div>", unsafe_allow_html=True)
    with c3: st.markdown(f"<div class='card'><h2>⚠️ {expiring}</h2><p>Expiring in 30 Days</p></div>", unsafe_allow_html=True)
    with c4: st.markdown(f"<div class='card'><h2>🤖 AI</h2><p>GPT-OSS 120B Active</p></div>", unsafe_allow_html=True)
    st.subheader("📋 Today's Medicines")
    if total==0:
        st.info("No medicines yet. Go to My Medicines to add.")
    else:
        st.dataframe(df, use_container_width=True)
    st.subheader("🩺 Quick AI Tip of the Day")
    if st.button("Get Today's Health Tip"):
        st.write(ask_ai("Give 1 short daily health tip about medicine safety in simple English.", model=FAST_MODEL))

# ---------- 2. MY MEDICINES ----------
elif menu == "💊 My Medicines":
    st.subheader("➕ Add New Medicine")
    with st.form("add_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Medicine / Product Name *", placeholder="e.g. Metformin")
            active = st.text_input("Active Ingredient *", placeholder="e.g. Metformin HCl")
            strength = st.text_input("Strength *", placeholder="e.g. 500 mg")
            form = st.selectbox("Dosage Form", ["Tablet","Capsule","Syrup","Injection","Inhaler","Eye Drops","Cream","Insulin Pen","Other"])
        with col2:
            qty = st.number_input("Quantity", min_value=0, value=1)
            expiry = st.date_input("Expiry Date", value=date.today()+timedelta(days=365))
            low_stock = st.number_input("Low Stock Threshold", min_value=0, value=1)
            time = st.time_input("Reminder Time", value=datetime.now().time())
            notes = st.text_input("Notes", placeholder="e.g. After food")
        submit = st.form_submit_button("✅ Add Medicine")
        if submit:
            if not name or not active or not strength:
                st.error("Please fill Name, Active Ingredient and Strength - Required *")
            else:
                new = pd.DataFrame([[name,active,strength,form,qty,str(expiry),low_stock,str(time),notes]], columns=COLS)
                st.session_state.df = pd.concat([st.session_state.df, new], ignore_index=True)
                save_data(st.session_state.df)
                st.success(f"{name} added successfully!")

    st.divider()
    st.subheader("📦 My Medicine List - Search / Delete / Edit")
    search = st.text_input("🔍 Search Medicine")
    df = st.session_state.df
    if search:
        df = df[df['Medicine Name'].str.contains(search, case=False, na=False)]
    st.dataframe(df, use_container_width=True)
    if len(df)>0:
        to_del = st.selectbox("Select to Delete", df['Medicine Name'].tolist())
        if st.button("🗑️ Delete Selected"):
            st.session_state.df = st.session_state.df[st.session_state.df['Medicine Name']!=to_del]
            save_data(st.session_state.df)
            st.success("Deleted!"); st.rerun()

# ---------- 3. AI EXPLAINER ----------
elif menu == "🤖 AI Medicine Explainer":
    st.subheader("🤖 AI Medicine Explainer - Understand in Simple Language")
    st.write("Type any medicine name. AI will explain like a teacher.")
    med = st.text_input("Medicine Name", placeholder="e.g. Metformin, Omeprazole, Insulin")
    lang = st.selectbox("Language", ["Simple English","English + Urdu","Urdu"])
    if st.button("✨ Explain with AI"):
        if not med:
            st.error("Please enter medicine name")
        else:
            with st.spinner("AI is thinking..."):
                prompt = f"Explain medicine {med} in {lang}. Cover: 1) What is it for? 2) How to take? 3) Common side effects 4) Who should NOT take? 5) Storage. Use simple bullets."
                st.markdown(ask_ai(prompt, model=SMART_MODEL))

# ---------- 4. INTERACTION CHECKER ----------
elif menu == "⚠️ Drug Interaction Checker":
    st.subheader("⚠️ Drug Interaction Checker - ML + GenAI Safety")
    st.warning("For education only. Always confirm with doctor/pharmacist.")
    m1 = st.text_input("Medicine 1", placeholder="e.g. Metformin")
    m2 = st.text_input("Medicine 2", placeholder="e.g. Omeprazole")
    if st.button("🔍 Check Interaction"):
        if not m1 or not m2:
            st.error("Enter both medicines")
        else:
            with st.spinner("Checking with GPT-OSS 120B Reasoning..."):
                prompt = f"Check drug interaction between {m1} and {m2}. Give: Risk Level (Safe / Caution / Dangerous), What happens, What to do, Should patient take together? Be clear."
                result = ask_ai(prompt, model=SMART_MODEL, temp=0.1)
                st.markdown(result)

# ---------- 5. REMINDERS ----------
elif menu == "⏰ Reminders":
    st.subheader("⏰ Today's Reminders")
    df = st.session_state.df
    if len(df)==0:
        st.info("No reminders yet. Add medicines first.")
    else:
        for i,row in df.iterrows():
            st.success(f"💊 **{row['Medicine Name']}** - {row['Strength']} - Take at **{row['Time']}** - Qty Left: {row['Quantity']} - {row['Notes']}")
    st.divider()
    if st.button("🔊 Speak Reminder (Text)"):
        st.write("Reminder: Time to take your medicine. Drink water. Take after food if advised.")

# ---------- 6. AI CHAT ----------
elif menu == "💬 AI Health Chat":
    st.subheader("💬 Ask MediTrack AI Anything")
    if "chat" not in st.session_state:
        st.session_state.chat = []
    for msg in st.session_state.chat:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])
    q = st.chat_input("Ask e.g. Can I take Omeprazole on empty stomach?")
    if q:
        st.session_state.chat.append({"role":"user","content":q})
        with st.chat_message("user"): st.write(q)
        with st.chat_message("assistant"):
            ans = ask_ai(q, model=FAST_MODEL)
            st.write(ans)
            st.session_state.chat.append({"role":"assistant","content":ans})

st.divider()
st.caption("⚠️ Disclaimer: MediTrack is for educational / information purpose only. Not a replacement for doctor advice. | Built with Python + Streamlit + Groq GPT-OSS")
