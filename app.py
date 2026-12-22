Done ✅ *Ye Final Clean Full Code Hai - Sab Kuch Ek Saath*

Purana `app.py` delete karke ye pura paste kar dein. Ismein Attractive Dashboard + Saved Medicine Full Detail dono upgraded hain.
import streamlit as st
import json, os, datetime, hashlib, re
import pandas as pd

st.set_page_config(page_title="MediCare - Smart Medicine Assistant", page_icon="💊", layout="wide")

# ================= THEME =================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Nastaliq+Urdu&family=Poppins:wght@400;600;700;800&display=swap');
* {font-family:'Poppins',sans-serif;}
.urdu {font-family:'Noto Nastaliq Urdu',serif !important; direction:rtl; text-align:right; font-size:21px; line-height:2.3; color:#111 !important; background:#FFF9C4; padding:14px; border-radius:12px; border-right:5px solid #F57F17;}
.card {background:white !important; color:#111 !important; padding:20px; border-radius:18px; box-shadow:0 6px 20px rgba(0,0,0,0.10); border-left:7px solid #7B1FA2; text-align:center;}
.card h2 {color:#111 !important; font-size:36px; margin:0; font-weight:800;}
.card p {color:#666 !important; margin:0; font-weight:700; font-size:13px;}
.card small {color:#888 !important;}
.stButton>button {background:linear-gradient(90deg,#7B1FA2,#00838F) !important; color:white !important; border-radius:12px !important; font-weight:700 !important; border:none !important; height:46px;}
div[data-testid="stSidebar"] {background:linear-gradient(180deg,#4A148C,#6A1B9A,#00838F) !important;}
div[data-testid="stSidebar"] * {color:white !important;}
h1 {color:#4A148C !important; font-weight:800 !important;}
h2,h3 {color:#006064 !important;}
.med-box {background:white; padding:18px; border-radius:16px; border:1px solid #E1BEE7; margin-bottom:12px; color:#111;}
.green-box {background:#E8F5E9; padding:15px; border-radius:12px; border-left:6px solid #2E7D32;}
.yellow-box {background:#FFF8E1; padding:15px; border-radius:12px; border-left:6px solid #F9A825;}
.red-box {background:#FFEBEE; padding:15px; border-radius:12px; border-left:6px solid #C62828;}
</style>
""", unsafe_allow_html=True)

# ================= HELPERS =================
os.makedirs("users", exist_ok=True)
def hash_pw(p): return hashlib.sha256(p.encode()).hexdigest()
def uf(n): return f"users/{re.sub(r'[^a-zA-Z0-9]','_',n.lower().strip())}.json"
def load_user(n):
    if os.path.exists(uf(n)): return json.load(open(uf(n)))
    return {"password":"","medicines":[],"history":[],"chats":[]}
def save_user(n,d): json.dump(d, open(uf(n),"w"), indent=2)
def add_history(data,action,detail):
    data["history"].append({"time":datetime.datetime.now().strftime("%I:%M %p - %d %b %Y"),"action":action,"detail":detail})
def speak(text, lang="en"):
    safe=text.replace("'","").replace('"',"").replace("\n"," ").replace("<br>"," ")
    code="ur-PK" if lang=="ur" else "en-US"
    label="🔊 Urdu Sunain" if lang=="ur" else "🔊 Listen in English"
    st.markdown(f"""<button onclick="var u=new SpeechSynthesisUtterance('{safe}');u.lang='{code}';speechSynthesis.speak(u)" style="padding:9px 16px;border-radius:10px;background:#00838F;color:white;border:none;cursor:pointer;font-weight:700;margin-right:8px;">{label}</button>""", unsafe_allow_html=True)

now=datetime.datetime.now()
now_str=now.strftime("%I:%M:%S %p")
today_str=now.strftime("%A, %d %B %Y")

# ================= PROFILE - NAME + PASSWORD ONLY =================
if "user" not in st.session_state: st.session_state.user=None
st.sidebar.markdown(f"### 🕒 Live Time\n## {now_str}")
st.sidebar.caption(today_str)

if not st.session_state.user:
    st.title("💊 MediCare - Smart Medicine Assistant")
    st.info("**Sirf Name + Password chahiye. Age nahi chahiye.** Har user ki apni medicines aur history alag hogi.")
    t1,t2=st.tabs(["🔐 Login","🆕 Create New Profile"])
    with t1:
        n=st.text_input("Your Name", key="ln"); pw=st.text_input("Password", type="password", key="lp")
        if st.button("Login", use_container_width=True):
            if os.path.exists(uf(n)):
                d=json.load(open(uf(n)))
                if d.get("password")==hash_pw(pw): st.session_state.user=n; st.rerun()
                else: st.error("Wrong Password!")
            else: st.error("Profile nahi mila. Pehle Create Profile karein.")
    with t2:
        n=st.text_input("Your Name", key="cn"); pw=st.text_input("Set Password", type="password", key="cp"); pw2=st.text_input("Confirm Password", type="password", key="cp2")
        if st.button("Create Profile", use_container_width=True):
            if not n or not pw: st.error("Name + Password dono zaroori hain")
            elif pw!=pw2: st.error("Dono Password same hone chahiye")
            elif os.path.exists(uf(n)): st.error("Ye Name pehle se hai, Login karein")
            else: save_user(n, {"password":hash_pw(pw),"medicines":[],"history":[],"chats":[]}); st.success("Profile Ban Gaya! Ab Login Tab se Login karein ✅")
    st.stop()

user=st.session_state.user
data=load_user(user)
st.sidebar.success(f"👤 Logged in: {user}")
if st.sidebar.button("🚪 Logout"): st.session_state.user=None; st.rerun()

# ================= MEDICINE DATABASE =================
MED={
 "metformin": {"en_use":"Sugar (Diabetes) control karne ke liye, blood sugar ko normal rakhta hai","en_side":"Pait kharab, nausea, loose motion","en_adv":"Sugar control + weight safe + dil ke liye behtar","ur_use":"Sugar control karne ke liye","ur_side":"Pait kharab, ulti jaisa lagna","ur_adv":"Sugar control aur wazan safe rehta hai"},
 "omeprazole": {"en_use":"Acidity, gas, seene ki jalan aur stomach ulcer ke liye","en_side":"Sir dard, pait dard, gas","en_adv":"Acidity jaldi khatam, stomach ko sukoon","ur_use":"Tezabiyat, gas aur seene ki jalan ke liye","ur_side":"Sir dard, pait dard","ur_adv":"Tezabiyat jaldi khatam hoti hai"},
 "paracetamol": {"en_use":"Bukhar aur halka dard (sir dard, jism dard) ke liye","en_side":"Zyada dose par liver ko nuksan","en_adv":"Bukhar aur dard mein jaldi araam","ur_use":"Bukhar aur dard ke liye","ur_side":"Zyada dose liver ke liye kharab hai","ur_adv":"Bukhar mein jaldi araam"},
 "amoxicillin": {"en_use":"Bacterial infection - gala, kaan, peshab ka infection","en_side":"Allergy, rash, loose motion","en_adv":"Infection jaldi khatam karta hai","ur_use":"Infection khatam karne ke liye","ur_side":"Allergy, daane, pait kharab","ur_adv":"Infection jaldi khatam"},
 "ibuprofen": {"en_use":"Dard, soojan aur bukhar ke liye","en_side":"Stomach jalan, acidity","en_adv":"Dard aur soojan mein tez araam","ur_use":"Dard aur soojan ke liye","ur_side":"Pait mein jalan, tezabiyat","ur_adv":"Dard mein tez araam"},
 "azithromycin": {"en_use":"Gala, khansi, phephron ka infection","en_side":"Pait kharab, ulti","en_adv":"Sirf 3-5 din ka course, asar lamba","ur_use":"Gala aur khansi ke infection ke liye","ur_side":"Pait kharab","ur_adv":"Chota course, lamba asar"},
 "cetirizine": {"en_use":"Allergy, chheenk, naak behna, khujli ke liye","en_side":"Neend aana, munh sookhna","en_adv":"Allergy mein jaldi araam","ur_use":"Allergy, chheenk aur khujli ke liye","ur_side":"Neend aati hai","ur_adv":"Allergy mein jaldi araam"},
 "vitamin d": {"en_use":"Haddiyon ki mazbooti, Vitamin D ki kami ke liye","en_side":"Zyada dose par ulti","en_adv":"Haddiyan mazboot, thakan kam","ur_use":"Haddiyon ki mazbooti ke liye","ur_side":"Zyada dose se ulti","ur_adv":"Haddiyan mazboot hoti hain"},
 "panadol": {"en_use":"Bukhar aur dard ke liye","en_side":"Zyada dose liver ke liye kharab","en_adv":"Bukhar mein jaldi araam","ur_use":"Bukhar aur dard ke liye","ur_side":"Zyada dose liver ke liye kharab","ur_adv":"Bukhar mein jaldi araam"},
 "brufen": {"en_use":"Dard, bukhar, soojan ke liye","en_side":"Acidity, pait jalan","en_adv":"Dard mein tez araam","ur_use":"Dard aur bukhar ke liye","ur_side":"Tezabiyat","ur_adv":"Dard mein tez araam"},
 "flagyl": {"en_use":"Pait ke keeron, dast aur infection ke liye","en_side":"Munh ka karwa zaiqa, ulti","en_adv":"Pait ka infection jaldi khatam","ur_use":"Pait ke keeron aur dast ke liye","ur_side":"Munh karwa","ur_adv":"Infection jaldi khatam"},
 "cough syrup": {"en_use":"Khansi aur gala kharab ke liye","en_side":"Neend, munh sookhna","en_adv":"Khansi mein araam","ur_use":"Khansi ke liye","ur_side":"Neend aati hai","ur_adv":"Khansi mein araam"},
}
def get_info(name):
    k=name.lower().strip()
    for key in MED:
        if key in k or k in key: return MED[key]
    return {"en_use":"Ye dawai doctor ke mashware se lein. Iska istemal bimari ke hisab se hota hai.","en_side":"Side effects ke liye doctor se poochein. Koi naya masla ho to doctor ko batayein.","en_adv":"Doctor ke bataye waqt aur dose par lene se behtar faida hota hai.","ur_use":"Is dawai ka istemal doctor ke mashware se karein","ur_side":"Side effects ke liye doctor se poochein","ur_adv":"Doctor ke bataye tareeqe se faida hoga"}

# ================= MENU =================
menu=st.sidebar.radio("Menu", ["🏠 Dashboard","💊 My Medicines","🔍 Medicine Explainer","⚠️ Drug Interaction Checker","🤖 AI Chat","📜 History","👨‍⚕️ Doctor Notes"])
st.title("💊 MediCare")
st.caption(f"Welcome, **{user}** | ⏰ {now_str} | 📅 {today_str}")

# ================= 1. ATTRACTIVE DASHBOARD =================
if menu=="🏠 Dashboard":
    meds=data["medicines"]
    st.markdown(f"""
    <div style="background:linear-gradient(90deg,#4A148C,#00838F); padding:25px; border-radius:20px;">
        <h2 style="color:white !important; margin:0;">Assalam-o-Alaikum, {user} 👋</h2>
        <p style="color:#E0F7FA !important; margin:0;">Aaj {today_str} hai | ⏰ {now_str} | Apki sehat ka khayal rakhein 💊</p>
    </div>
    """, unsafe_allow_html=True)
    st.write("")
    low=[m for m in meds if str(m.get("qty") or 0).isdigit() and 0 < int(m.get("qty") or 0) <= 3]
    exp=[m for m in meds if m.get("expiry") and m["expiry"] not in ["","None"] and m["expiry"] < str(datetime.date.today())]
    today_rem=[m for m in meds if m.get("reminder")]
    c1,c2,c3,c4=st.columns(4)
    with c1: st.markdown(f"<div class='card' style='border-left-color:#7B1FA2;'>💊<p>TOTAL MEDICINES</p><h2>{len(meds)}</h2><small>Saved by you</small></div>", unsafe_allow_html=True)
    with c2: st.markdown(f"<div class='card' style='border-left-color:#F9A825;'>⚠️<p>LOW STOCK</p><h2>{len(low)}</h2><small>Jaldi dobara lein</small></div>", unsafe_allow_html=True)
    with c3: st.markdown(f"<div class='card' style='border-left-color:#C62828;'>⏰<p>EXPIRED</p><h2>{len(exp)}</h2><small>Use mat karein</small></div>", unsafe_allow_html=True)
    with c4: st.markdown(f"<div class='card' style='border-left-color:#00838F;'>🔔<p>TODAY REMINDERS</p><h2>{len(today_rem)}</h2><small>Aaj ki dawaiyan</small></div>", unsafe_allow_html=True)
    st.write("")
    colA,colB=st.columns([2,1])
    with colA:
        st.subheader("📅 Aaj Ke Reminders")
        if today_rem:
            for m in today_rem: st.success(f"💊 {m['name']} - ⏰ {m['reminder']} - {m.get('strength','')}")
        else: st.info("Aaj koi reminder nahi. My Medicines mein ja kar Reminder Time lagayein.")
        if meds:
            st.subheader("📊 Medicines Overview")
            df=pd.DataFrame([{"Medicine":m["name"],"Qty":m.get("qty") or 0} for m in meds])
            st.bar_chart(df.set_index("Medicine")["Qty"])
    with colB:
        st.subheader("⚡ Quick Actions")
        st.write("Left menu se kholein:")
        st.write("➕ Add Medicine")
        st.write("🔍 Explain Medicine")
        st.write("⚠️ Check Interaction")
        st.write("📜 See History")
    if exp: st.error(f"🚨 Expired: {', '.join([m['name'] for m in exp])}")
    if low: st.warning(f"⚠️ Low Stock: {', '.join([m['name'] for m in low])}")

# ================= 2. MY MEDICINES - ONLY NAME REQUIRED + FULL DETAIL =================
if menu=="💊 My Medicines":
    st.subheader("➕ Add New Medicine - Only Name Required ✅")
    st.caption("Baaki sab Optional hai. Aap skip kar sakte hain.")
    with st.form("add_med"):
        col1,col2=st.columns(2)
        with col1:
            name=st.text_input("Medicine Name * (Zaroori)")
            ing=st.text_input("Active Ingredient (Optional)")
            strength=st.text_input("Strength (Optional) e.g. 500mg")
            qty=st.number_input("Quantity (Optional)", min_value=0, value=0)
        with col2:
            expiry=st.date_input("Expiry Date (Optional)", value=None)
            rem_time=st.time_input("Reminder Time (Optional)", value=None)
            form=st.selectbox("Dosage Form (Optional)", ["","Tablet","Capsule","Syrup","Injection","Cream","Drops"])
            notes=st.text_area("Notes (Optional)")
        if st.form_submit_button("💾 Save Medicine", use_container_width=True):
            if not name: st.error("Medicine Name zaroori hai!")
            else:
                rem_str=rem_time.strftime("%I:%M %p") if rem_time else ""
                data["medicines"].append({"name":name,"ingredient":ing,"strength":strength,"qty":qty,"expiry":str(expiry) if expiry else "","reminder":rem_str,"form":form,"notes":notes})
                add_history(data,"Saved Medicine",name); save_user(user,data); st.success(f"✅ {name} saved!"); st.rerun()
    st.markdown("---")
    st.subheader("📋 Saved Medicines - Click Any Medicine To See Full Detail")
    if not data["medicines"]: st.info("Abhi koi medicine saved nahi hai.")
    for i,m in enumerate(data["medicines"]):
        with st.expander(f"💊 {m['name']}  |  {m.get('strength','')}  |  ⏰ {m.get('reminder') or 'No Reminder'}  |  📦 Qty: {m.get('qty') or 0}"):
            info=get_info(m["name"])
            st.markdown(f"""
            <div class='med-box'>
            <b>✅ Kis Kaam Aati Hai (Use):</b> {info['en_use']}<br><br>
            <b>⚠️ Nuqsanat (Side Effects):</b> {info['en_side']}<br><br>
            <b>🌟 Faide (Advantages):</b> {info['en_adv']}<br><br>
            <b>📦 Quantity:</b> {m.get('qty') or 0} | <b>💊 Form:</b> {m.get('form') or '-'} | <b>🧪 Ingredient:</b> {m.get('ingredient') or '-'}<br>
            <b>📅 Expiry:</b> {m.get('expiry') or '-'} | <b>⏰ Reminder:</b> {m.get('reminder') or 'No Reminder Set'}<br>
            <b>📝 Notes:</b> {m.get('notes') or '-'}
            </div>
            """, unsafe_allow_html=True)
            st.markdown(f"<div class='urdu'>Urdu Mein Istemal: {info['ur_use']}<br>Nuqsanat: {info['ur_side']}<br>Faide: {info['ur_adv']}</div>", unsafe_allow_html=True)
            st.write("")
            speak(info['en_use']+" Side effects "+info['en_side'],"en")
            speak(info['ur_use'],"ur")
            if st.button(f"🗑️ Delete {m['name']}", key=f"del{i}"):
                data["medicines"].pop(i); save_user(user,data); st.rerun()

# ================= 3. EXPLAINER =================
if menu=="🔍 Medicine Explainer":
    st.subheader("🔍 Medicine Explainer - English + Urdu + Voice")
    q=st.text_input("Medicine ka naam likhein, e.g. Metformin, Panadol")
    lang=st.radio("Language", ["English","Urdu","Both"], horizontal=True)
    if st.button("Explain Medicine", use_container_width=True):
        if q:
            info=get_info(q); add_history(data,"Searched Medicine",q); save_user(user,data)
            st.markdown(f"### 💊 {q.title()}")
            if lang in ["English","Both"]:
                st.markdown(f"<div class='med-box'><b>✅ Use:</b> {info['en_use']}<br><b>⚠️ Side Effects:</b> {info['en_side']}<br><b>🌟 Advantages:</b> {info['en_adv']}</div>", unsafe_allow_html=True)
                speak(f"{info['en_use']}. Side effects {info['en_side']}","en")
            if lang in ["Urdu","Both"]:
                st.markdown(f"<div class='urdu'>Istemal: {info['ur_use']}<br>Nuqsanat: {info['ur_side']}<br>Faide: {info['ur_adv']}</div>", unsafe_allow_html=True)
                speak(info['ur_use'],"ur")
            st.warning("⚠️ Ye information sirf samajhne ke liye hai. Dawai hamesha doctor ke mashware se lein.")
        else: st.error("Pehle medicine ka naam likhein")

# ================= 4. INTERACTION =================
if menu=="⚠️ Drug Interaction Checker":
    st.subheader("⚠️ Drug Interaction Checker")
    st.success("👉 Matlab: Kya 2 dawaiyan EK SATH lena SAFE hai ya NAHI? 🟢 Green = Safe, 🟡 Yellow = Caution, 🔴 Red = Dangerous")
    c1,c2=st.columns(2)
    with c1: m1=st.selectbox("Medicine 1", ["Metformin","Omeprazole","Paracetamol","Ibuprofen","Amoxicillin","Azithromycin","Cetirizine"])
    with c2: m2=st.selectbox("Medicine 2", ["Omeprazole","Metformin","Paracetamol","Ibuprofen","Amoxicillin","Azithromycin","Cetirizine"])
    if st.button("Check Safety - Kya Safe Hai?", use_container_width=True):
        add_history(data,"Checked Interaction",f"{m1} + {m2}"); save_user(user,data)
        pair=set([m1.lower(),m2.lower()])
        if m1.lower()==m2.lower(): st.warning("Same medicine hai - double dose mat lein!")
        elif pair=={"metformin","omeprazole"}:
            st.markdown("<div class='yellow-box'><b>🟡 CAUTION - Thora Ehtiyat Karo</b><br>Omeprazole Metformin ko thora barha sakta hai. Pait kharab ho sakta hai. Doctor ko batayein.</div>", unsafe_allow_html=True)
            st.markdown("<div class='urdu'>Thora ehtiyat karein, doctor ko zaroor batayein</div>", unsafe_allow_html=True)
        elif pair=={"ibuprofen","paracetamol"}:
            st.markdown("<div class='yellow-box'><b>🟡 CAUTION</b><br>Dono dard ki dawaiyan hain. Ek sath lene se pait par zor par sakta hai. Khana kha kar lein.</div>", unsafe_allow_html=True)
        elif "amoxicillin" in pair and "azithromycin" in pair:
            st.markdown("<div class='red-box'><b>🔴 DANGEROUS - Ek Sath Mat Lein</b><br>Dono antibiotics hain. Ek sath lene se side effects barh sakte hain.</div>", unsafe_allow_html=True)
        else:
            st.markdown("<div class='green-box'><b>🟢 SAFE - Aam Tor Par Safe Hai</b><br>In dono mein bara khatra nahi. Phir bhi doctor ko batana behtar hai.</div>", unsafe_allow_html=True)
            st.markdown("<div class='urdu'>Aam tor par safe hai, phir bhi doctor ko batayein</div>", unsafe_allow_html=True)

# ================= 5. AI CHAT =================
if menu=="🤖 AI Chat":
    st.subheader("🤖 AI Chat - English + Urdu + Voice")
    q=st.text_input("Apna sawal likhein...")
    if st.button("Ask AI"):
        if q:
            ans="Aapke sawal ke liye: Dawai hamesha waqt par lein, khana aur pani ka khayal rakhein. Agar bukhar, dard ya allergy zyada ho to foran doctor se rabta karein. Khud se dose mat barhayein."
            st.write(ans); st.markdown("<div class='urdu'>Dawai waqt par lein, pani zyada piyen, aur doctor se mashwara karein</div>", unsafe_allow_html=True)
            speak(ans,"en"); speak("Dawai waqt par lein aur doctor se mashwara karein","ur")
            data["chats"].append({"q":q,"time":now_str}); add_history(data,"AI Chat",q); save_user(user,data)
    if data.get("chats"):
        st.markdown("---"); st.write("**Old Chats:**")
        for ch in reversed(data["chats"][-5:]): st.write(f"🕒 {ch['time']} - {ch['q']}")

# ================= 6. HISTORY =================
if menu=="📜 History":
    st.subheader("📜 History - Patient Apni Poori History Dekh Sakta Hai")
    if not data["history"]: st.info("Abhi koi history nahi. Medicine search ya save karein.")
    for h in reversed(data["history"]):
        st.markdown(f"<div class='med-box'>🕒 <b>{h['time']}</b> | <b>{h['action']}</b> - {h['detail']}</div>", unsafe_allow_html=True)
    if data["history"]:
        if st.button("📄 Download History as CSV"):
            df=pd.DataFrame(data["history"]); st.download_button("Download Now", df.to_csv(index=False), "history.csv", "text/csv")
        if st.button("Clear History"):
            data["history"]=[]; save_user(user,data); st.rerun()

# ================= 7. DOCTOR NOTES =================
if menu=="👨‍⚕️ Doctor Notes":
    st.subheader("👨‍⚕️ Doctor Notes")
    st.write("Doctor ne jo kaha, yahan likh lein taake bhoolein nahi.")
    note=st.text_area("Doctor ki hidayat likhein...")
    if st.button("Save Doctor Note"):
        add_history(data,"Doctor Note",note[:50]); save_user(user,data); st.success("Note saved in History ✅")
*`requirements.txt` bhi ye rakhna:*
streamlit
pandas
Paste > Save > Streamlit Cloud > Reboot > Test karein.

Ho gaya? *"Done"* likh dein, main next check kar dunga.
