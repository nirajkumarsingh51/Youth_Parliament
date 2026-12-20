import io
import re
import html
import itertools
from collections import Counter
from datetime import datetime

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Youth Parliament Analytics",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ===================== DESIGN =====================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] { font-family: Inter, sans-serif; }
.stApp { background: #F3F6FB; }
.block-container { padding-top: 1.4rem; max-width: 1500px; }

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"] { background: linear-gradient(180deg,#14243D,#1B3558); }
[data-testid="stSidebar"] * { color: white; }
[data-testid="stSidebar"] .stButton button {
    background: #2864B4 !important; color: #FFFFFF !important;
    border: none !important; border-radius: 10px !important;
    font-weight: 600; width: 100%;
}
[data-testid="stSidebar"] .stButton button:hover { background: #3B7BD0 !important; }

/* ---------- Hero ---------- */
.hero {
    background: linear-gradient(120deg,#14243D 0%,#2864B4 100%);
    padding: 32px; border-radius: 20px; color: white; margin-bottom: 22px;
    box-shadow: 0 10px 30px rgba(40,100,180,.25);
}
.hero h1 { color: white; font-size: 34px; margin: 4px 0; padding: 0; }
.hero h3 { color: #D9E8FA; font-weight: 500; margin: 0 0 8px 0; }
.hero p { color: #D9E8FA; margin: 0 0 12px 0; }
.hero .eyebrow { letter-spacing: 2px; font-size: 12px; color: #A8D0FF; font-weight: 700; }
.chip {
    display: inline-block; background: rgba(255,255,255,.15); color: #fff;
    padding: 5px 12px; border-radius: 999px; font-size: 12px; margin: 4px 6px 0 0;
    border: 1px solid rgba(255,255,255,.25);
}

/* ---------- Section label ---------- */
.section { color: #2864B4; font-size: 12px; font-weight: 800; letter-spacing: 2px; }

/* ---------- KPI cards (auto responsive grid) ---------- */
.kpi-grid {
    display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
    gap: 14px; margin: 10px 0 18px 0;
}
.kpi {
    background: #fff; border-radius: 16px; padding: 18px 18px 14px 18px;
    border: 1px solid #E5EAF2; border-top: 4px solid var(--accent);
    box-shadow: 0 4px 14px rgba(0,0,0,.05); transition: transform .15s ease, box-shadow .15s ease;
}
.kpi:hover { transform: translateY(-3px); box-shadow: 0 10px 24px rgba(0,0,0,.09); }
.kpi-icon { font-size: 22px; }
.kpi-label { color: #64748B; font-size: 12px; font-weight: 700; letter-spacing: .6px; text-transform: uppercase; margin-top: 4px; }
.kpi-value { color: #14243D; font-size: 30px; font-weight: 800; line-height: 1.15; margin-top: 2px; }
.kpi-sub { color: #94A3B8; font-size: 12px; margin-top: 2px; }

/* ---------- Insight box ---------- */
.insight {
    background: #fff; border: 1px solid #E5EAF2; border-left: 5px solid #169B78;
    border-radius: 14px; padding: 14px 18px; margin-bottom: 10px; color: #334155;
}
.insight b { color: #14243D; }

/* ---------- Charts as cards ---------- */
[data-testid="stPlotlyChart"] {
    background: #fff; border: 1px solid #E5EAF2; border-radius: 16px;
    padding: 8px; box-shadow: 0 4px 14px rgba(0,0,0,.04); margin-bottom: 12px;
}

/* ---------- Tabs ---------- */
.stTabs [data-baseweb="tab-list"] { gap: 6px; overflow-x: auto; flex-wrap: nowrap; padding-bottom: 4px; }
.stTabs [data-baseweb="tab"] {
    background: #fff; border-radius: 999px; padding: 8px 18px;
    border: 1px solid #E5EAF2; white-space: nowrap; height: auto;
}
.stTabs [aria-selected="true"] { background: #2864B4 !important; }
.stTabs [aria-selected="true"] * { color: #fff !important; }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display: none; }

/* ---------- Student response cards ---------- */
.resp-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(290px, 1fr)); gap: 12px; margin: 8px 0 18px 0; }
.resp {
    background: #fff; border: 1px solid #E5EAF2; border-left: 4px solid #2864B4;
    border-radius: 12px; padding: 12px 14px; color: #1E293B; font-size: 14px;
    line-height: 1.5; box-shadow: 0 2px 8px rgba(0,0,0,.03);
}
.resp small { color: #94A3B8; font-weight: 700; display: block; margin-bottom: 4px; }

/* ---------- Duplicate badge ---------- */
.badge-red { background:#FDECEC; color:#B42318; padding:3px 10px; border-radius:999px; font-weight:700; font-size:12px; }
.badge-green { background:#E8F7F0; color:#067647; padding:3px 10px; border-radius:999px; font-weight:700; font-size:12px; }

/* ===== INPUT AND UPLOADER THEME FIXES ===== */
.stApp input, .stApp textarea, .stApp [data-baseweb="select"] > div {
    background-color: #FFFFFF !important; color: #1E293B !important; border-color: #CBD5E1 !important;
}
[data-testid="stSidebar"] [data-baseweb="select"] * { color: #1E293B !important; }
[data-baseweb="tag"] { background: #2864B4 !important; }
[data-baseweb="tag"] * { color: #FFFFFF !important; }
[data-testid="stSidebar"] input { background: #FFFFFF !important; color: #1E293B !important; }
[data-testid="stDateInput"] input { background: #FFFFFF !important; color: #1E293B !important; border: 1px solid #CBD5E1 !important; }
[data-baseweb="calendar"], [data-baseweb="calendar"] * { background: #FFFFFF !important; color: #1E293B !important; }
[data-baseweb="popover"], [data-baseweb="popover"] ul, [data-baseweb="menu"] { background: #FFFFFF !important; color: #1E293B !important; }
.stApp input::placeholder { color: #64748B !important; }
.stApp input:focus, .stApp textarea:focus {
    border-color: #2864B4 !important; box-shadow: 0 0 0 2px rgba(40,100,180,.15) !important;
}

/* ---------- Responsive ---------- */
@media (max-width: 900px) {
    .block-container { padding: 1rem .9rem; }
    .hero { padding: 22px; }
    .hero h1 { font-size: 26px; }
}
@media (max-width: 640px) {
    .hero { padding: 18px; border-radius: 14px; }
    .hero h1 { font-size: 22px; }
    .hero h3 { font-size: 15px; }
    .kpi-grid { grid-template-columns: repeat(2, 1fr); gap: 10px; }
    .kpi { padding: 14px 12px; }
    .kpi-value { font-size: 24px; }
    .kpi-label { font-size: 10px; }
    .stTabs [data-baseweb="tab"] { padding: 6px 12px; font-size: 13px; }
}
</style>
""", unsafe_allow_html=True)

PALETTE = ["#2864B4", "#169B78", "#E49B42", "#DC6470", "#8665C5", "#54A8C7", "#F2C14E", "#7A8CA5"]
_ids = itertools.count()


def uid():
    return f"chart_{next(_ids)}"


# ===================== LIVE GOOGLE SHEETS DATA =====================

SHEET_ID = "1sAaUUOGWGMX7mQmj0Cett4qRr77fwHEchy8KoEx4rWM"
SHEET_NAME = "Form Responses 1"

# IMPORTANT: apne "Form Responses 1" tab ka GID yahan daalein
# (Google Sheets URL me #gid= ke baad wala number).
SHEET_GID = "0"

SHEET_URL = (
    f"https://docs.google.com/spreadsheets/d/"
    f"{SHEET_ID}/gviz/tq?tqx=out:csv&gid={SHEET_GID}"
)


@st.cache_data(ttl=60)
def load_live_google_sheet():
    return pd.read_csv(SHEET_URL)


# ===================== SIDEBAR =====================

st.sidebar.markdown("# 🏛️ YOUTH PARLIAMENT")
st.sidebar.caption("LIVE IMPACT ANALYTICS PLATFORM")
st.sidebar.divider()

try:
    raw = load_live_google_sheet()
    if raw.empty:
        st.warning("Google Sheet connected hai lekin usme koi record nahi hai.")
        st.stop()
    st.sidebar.success("🟢 Google Sheets Connected")
    st.sidebar.caption(f"Worksheet: {SHEET_NAME}")
except Exception as e:
    st.error("Google Sheets Connection Failed")
    st.warning("Sharing permissions, Sheet GID aur internet connection check karein.")
    st.error(str(e))
    st.stop()

if st.sidebar.button("🔄 Refresh Live Data"):
    st.cache_data.clear()
    st.rerun()

# ===================== BASIC CLEANING =====================
# NOTE: completely empty rows hata di jati hain, lekin completely empty
# COLUMNS ab drop nahi hote - unme display/export me "NaN" fill hota hai.

raw = raw.copy()
raw.columns = raw.columns.astype(str).str.strip()
raw = raw.dropna(how="all")  # original index (sheet row) preserve rehta hai

for col in raw.select_dtypes(include="object").columns:
    raw[col] = raw[col].replace(r"^\s*$", pd.NA, regex=True)

empty_columns = [c for c in raw.columns if raw[c].isna().all()]

# ===================== COLUMN DETECTION =====================

COLUMN_HINTS = {
    "experience": "How would you rate your overall experience",
    "skills": "What new skills did you develop",
    "confidence": "Did the event help you overcome your fear",
    "opinions": "Did you feel that you had enough opportunity",
    "organisation": "How would you rate the event's organisation",
    "duration": "Was the duration of the event appropriate",
    "additions": "What would you like to see added",
    "participate": "Would you like to participate",
    "leadership": "Would you be interested in taking up",
    "course": "Course",
    "name": "Name",
    "email": "Email address",
    "roll": "College Roll",
    "timestamp": "Timestamp",
    "enjoyed": "What did you enjoy the most",
    "memorable": "What was the most memorable moment",
    "improve": "What do you think could have been better",
    "idea": "If you could introduce ONE new idea",
    "learning": "Youth Parliament taught me",
    "message": "Any message for the organising team",
    "appreciation": "Any special appreciation",
}


def detect(hint, columns):
    h = hint.lower()
    for c in columns:
        if c.lower().startswith(h):
            return c
    for c in columns:
        if h in c.lower():
            return c
    return None


C = {k: detect(v, raw.columns) for k, v in COLUMN_HINTS.items()}

# ===================== DUPLICATE DETECTION =====================


def duplicate_key_columns():
    """Duplicate pehchanne ka rule: email > roll no > name+course > poori row."""
    if C["email"]:
        return [C["email"]], "Email address"
    if C["roll"]:
        return [C["roll"]], "College Roll"
    if C["name"] and C["course"]:
        return [C["name"], C["course"]], "Name + Course"
    others = [c for c in raw.columns if c != C["timestamp"]]
    return others, "Poori row (Timestamp ke bina)"


def build_key(frame, cols):
    parts = frame[cols].astype("string").apply(lambda s: s.str.strip().str.lower())
    key = parts.fillna("").apply(" | ".join, axis=1)
    return key.mask(frame[cols].isna().all(axis=1))  # khaali key = duplicate nahi


def mask_value(v):
    s = str(v)
    if "@" in s:
        user, domain = s.split("@", 1)
        return user[:2] + "***@" + domain
    return (s[:2] + "***") if len(s) > 2 else "***"


st.sidebar.subheader("🧹 Duplicate Control")
remove_dups = st.sidebar.toggle("Duplicates remove karein", value=True)
keep_choice = st.sidebar.radio(
    "Kaun sa record rakhna hai?",
    ["Pehla (First)", "Latest (Last)"],
    horizontal=True,
)
keep_arg = "first" if keep_choice.startswith("Pehla") else "last"
show_identity = st.sidebar.toggle("Duplicate table me poori identity dikhayein", value=False)

key_cols, key_label = duplicate_key_columns()
dup_key = build_key(raw, key_cols)
in_group = dup_key.notna() & dup_key.duplicated(keep=False)
removed_mask = dup_key.notna() & dup_key.duplicated(keep=keep_arg)

dups_removed = int(removed_mask.sum())
clean = raw[~removed_mask].reset_index(drop=True) if remove_dups else raw.reset_index(drop=True)
raw_count = len(raw)

# ===================== FILTERS =====================

df = clean.copy()
st.sidebar.divider()
st.sidebar.subheader("📊 Data Filters")

if C["course"]:
    available = sorted(df[C["course"]].dropna().unique())
    if available:
        selected = st.sidebar.multiselect("Select Course", available, default=available)
        df = df[df[C["course"]].isin(selected) | df[C["course"]].isna()]

if C["timestamp"]:
    parsed = pd.to_datetime(df[C["timestamp"]], errors="coerce", dayfirst=True)
    if parsed.notna().any():
        df["_date"] = parsed
        d_min, d_max = parsed.min().date(), parsed.max().date()
        date_range = st.sidebar.date_input(
            "Date Range", value=(d_min, d_max), min_value=d_min, max_value=d_max
        )
        if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
            df = df[df["_date"].dt.date.between(date_range[0], date_range[1])]

N = len(df)
if N == 0:
    st.warning("Selected filters ke liye koi data nahi mila.")
    st.stop()

st.sidebar.divider()
st.sidebar.caption(f"Raw records: {raw_count}")
st.sidebar.caption(f"Duplicates removed: {dups_removed if remove_dups else 0}")
st.sidebar.caption(f"After filters: {N}")

# ===================== ANALYTICS HELPERS =====================


def get_counts(key):
    col = C.get(key)
    if not col:
        return pd.Series(dtype=int)
    return df[col].dropna().value_counts()


def multi_counts(key):
    col = C.get(key)
    if not col:
        return pd.Series(dtype=int)
    values = []
    for answer in df[col].dropna():
        values.extend([x.strip() for x in re.split(r"[,;\n]", str(answer)) if x.strip()])
    return pd.Series(Counter(values), dtype=int).sort_values(ascending=False)


def pct(value):
    return round(value / N * 100, 1) if N else 0


def style_fig(fig, title, height):
    fig.update_layout(
        title=dict(text=title, font=dict(size=16, color="#14243D")),
        height=height,
        template="plotly_white",
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(family="Inter, sans-serif", color="#334155"),
        margin=dict(t=60, b=30, l=20, r=20),
    )
    return fig


def donut(key, title):
    data = get_counts(key)
    if data.empty:
        st.info(f"{title}: data available nahi hai.")
        return
    fig = px.pie(names=data.index, values=data.values, hole=0.62, color_discrete_sequence=PALETTE)
    fig.update_traces(
        textinfo="percent",
        textposition="inside",
        marker=dict(line=dict(color="white", width=2)),
        hovertemplate="%{label}: %{value} (%{percent})<extra></extra>",
    )
    style_fig(fig, title, 420)
    fig.update_layout(
        legend=dict(orientation="h", y=-0.08, x=0.5, xanchor="center"),
        annotations=[dict(
            text=f"<b>{int(data.sum())}</b><br>responses",
            x=0.5, y=0.5, showarrow=False, font=dict(size=16, color="#14243D"),
        )],
    )
    st.plotly_chart(fig, width="stretch", key=uid())


def bar(data, title, color="#2864B4", top=15):
    if data.empty:
        st.info(f"{title}: data available nahi hai.")
        return
    data = data.head(top)
    chart = data.rename_axis("Category").reset_index(name="Responses")
    fig = px.bar(chart, x="Responses", y="Category", orientation="h",
                 text="Responses", color_discrete_sequence=[color])
    fig.update_traces(textposition="outside", cliponaxis=False, marker_line_width=0)
    style_fig(fig, title, max(340, len(data) * 42 + 90))
    fig.update_layout(yaxis=dict(categoryorder="total ascending", title=None), xaxis_title=None)
    st.plotly_chart(fig, width="stretch", key=uid())


def kpi_grid(items):
    cards = "".join(
        f'<div class="kpi" style="--accent:{color}"><div class="kpi-icon">{icon}</div>'
        f'<div class="kpi-label">{label}</div><div class="kpi-value">{value}</div>'
        f'<div class="kpi-sub">{sub}</div></div>'
        for icon, label, value, sub, color in items
    )
    st.markdown(f'<div class="kpi-grid">{cards}</div>', unsafe_allow_html=True)


def text_section(key, title):
    st.subheader(title)
    col = C.get(key)
    if not col:
        st.info("Column nahi mila.")
        return
    answers = df[col].dropna().astype(str)
    if answers.empty:
        st.info("Abhi tak koi response nahi.")
        return
    query = st.text_input("🔎 Search", key=f"search_{key}_{title}", placeholder="Keyword likhein...")
    if query:
        answers = answers[answers.str.contains(query, case=False, na=False, regex=False)]
    st.caption(f"{len(answers)} responses")
    limit = 60
    cards = "".join(
        f'<div class="resp"><small>RESPONSE {i}</small>{html.escape(a)}</div>'
        for i, a in enumerate(answers.head(limit), 1)
    )
    st.markdown(f'<div class="resp-grid">{cards}</div>', unsafe_allow_html=True)
    if len(answers) > limit:
        st.caption(f"Top {limit} dikhaye gaye. Baaki ke liye Reports tab se data download karein.")


# ===================== HEADER =====================

now_txt = datetime.now().strftime("%d %b %Y, %I:%M %p")
st.markdown(f"""
<div class="hero">
<div class="eyebrow">STUDENT FEEDBACK &amp; PERFORMANCE REPORT</div>
<h1>🏛️ YOUTH PARLIAMENT</h1>
<h3>Chapter 01 | Impact Analytics Dashboard</h3>
<p>Student Satisfaction • Learning Outcomes • Future Planning</p>
<span class="chip">🟢 Live Google Sheets</span>
<span class="chip">👥 {N} unique responses</span>
<span class="chip">🧹 {dups_removed if remove_dups else 0} duplicates removed</span>
<span class="chip">🕒 Updated {now_txt}</span>
</div>
""", unsafe_allow_html=True)

# ===================== KPI CARDS =====================

st.markdown('<div class="section">EXECUTIVE OVERVIEW</div>', unsafe_allow_html=True)
st.header("Performance at a Glance")

ratings = get_counts("experience")
positive = ratings.get("Excellent", 0) + ratings.get("Very Good", 0)


def count_match(key, pattern):
    col = C.get(key)
    if not col:
        return 0
    return int(df[col].astype(str).str.contains(pattern, case=False, na=False).sum())


significant = count_match("confidence", "significantly")
participation = count_match("participate", "definitely|yes")
leadership = count_match("leadership", "yes")

kpi_grid([
    ("👥", "Unique Responses", N, f"Raw: {raw_count}", "#2864B4"),
    ("🧹", "Duplicates Removed", dups_removed if remove_dups else 0, f"Rule: {key_label}", "#DC6470"),
    ("⭐", "Positive Ratings", f"{pct(positive)}%", "Excellent + Very Good", "#E49B42"),
    ("💪", "Confidence Improved", f"{pct(significant)}%", "Public speaking", "#169B78"),
    ("🏛️", "Chapter 2 Interest", f"{pct(participation)}%", "Want to participate", "#8665C5"),
    ("🎖️", "Leadership Interest", f"{pct(leadership)}%", "Ready to lead", "#54A8C7"),
    ("🌟", "Excellent Ratings", int(ratings.get("Excellent", 0)), "Top rating", "#F2C14E"),
    ("🎓", "Courses", df[C["course"]].nunique() if C["course"] else 0, "Participating", "#7A8CA5"),
])

st.divider()

# ===================== NAVIGATION =====================

tabs = st.tabs([
    "📊 Overview",
    "⭐ Experience",
    "🎓 Skills & Learning",
    "🏛️ Chapter 2",
    "💬 Student Feedback",
    "🔁 Duplicates",
    "📁 Reports",
])

# ===================== OVERVIEW =====================

with tabs[0]:
    st.header("Executive Analytics")

    insights = []
    if not ratings.empty:
        insights.append(f"Sabse zyada log ne experience ko <b>{html.escape(str(ratings.index[0]))}</b> rate kiya ({pct(ratings.iloc[0])}%).")
    if C["course"] and not df[C["course"]].dropna().empty:
        top_course = df[C["course"]].value_counts()
        insights.append(f"Sabse zyada participation <b>{html.escape(str(top_course.index[0]))}</b> course se hai ({int(top_course.iloc[0])} students).")
    skills_c = multi_counts("skills")
    if not skills_c.empty:
        insights.append(f"Sabse popular skill: <b>{html.escape(str(skills_c.index[0]))}</b>.")
    adds_c = multi_counts("additions")
    if not adds_c.empty:
        insights.append(f"Chapter 2 ke liye sabse zyada demand: <b>{html.escape(str(adds_c.index[0]))}</b>.")
    for line in insights:
        st.markdown(f'<div class="insight">💡 {line}</div>', unsafe_allow_html=True)

    g, a = st.columns([1, 2])
    with g:
        fig = go.Figure(go.Indicator(
            mode="gauge+number", value=pct(positive), number={"suffix": "%"},
            gauge={
                "axis": {"range": [0, 100]}, "bar": {"color": "#2864B4"},
                "steps": [{"range": [0, 50], "color": "#FDECEC"},
                          {"range": [50, 75], "color": "#FFF4E0"},
                          {"range": [75, 100], "color": "#E8F7F0"}],
            },
        ))
        style_fig(fig, "Satisfaction Score", 420)
        st.plotly_chart(fig, width="stretch", key=uid())
    with a:
        donut("experience", "Overall Experience")

    a, b = st.columns(2)
    with a:
        donut("organisation", "Event Organisation")
    with b:
        donut("confidence", "Public Speaking Confidence")

    a, b = st.columns(2)
    with a:
        donut("opinions", "Opportunity to Express Opinions")
    with b:
        donut("duration", "Event Duration Satisfaction")

    if C["course"]:
        bar(df[C["course"]].value_counts(), "Course-wise Participation")

    if "_date" in df.columns:
        timeline = df["_date"].dropna().dt.date.value_counts().sort_index()
        if not timeline.empty:
            fig = px.area(x=timeline.index, y=timeline.values, markers=True,
                          labels={"x": "Date", "y": "Responses"})
            fig.update_traces(line_color="#2864B4", line_width=3, fillcolor="rgba(40,100,180,.15)")
            style_fig(fig, "Response Timeline", 380)
            st.plotly_chart(fig, width="stretch", key=uid())

# ===================== EXPERIENCE =====================

with tabs[1]:
    st.header("Student Experience Analysis")

    a, b = st.columns(2)
    with a:
        donut("experience", "Overall Satisfaction")
    with b:
        donut("organisation", "Event Management")

    donut("duration", "Duration Feedback")

    if C["course"] and C["experience"]:
        ct = pd.crosstab(df[C["course"]], df[C["experience"]])
        if not ct.empty:
            fig = px.bar(ct, barmode="stack", color_discrete_sequence=PALETTE,
                         labels={"value": "Responses", "index": "Course"})
            style_fig(fig, "Experience Rating by Course", 420)
            fig.update_layout(legend=dict(orientation="h", y=-0.2, title=None))
            st.plotly_chart(fig, width="stretch", key=uid())

    text_section("enjoyed", "What Students Enjoyed Most")
    text_section("memorable", "Memorable Moments")
    text_section("improve", "Chapter 1 Improvement Suggestions")

# ===================== LEARNING =====================

with tabs[2]:
    st.header("Learning & Development")

    a, b = st.columns(2)
    with a:
        donut("confidence", "Confidence Improvement")
    with b:
        donut("opinions", "Freedom of Expression")

    bar(multi_counts("skills"), "Skills Developed", "#8665C5")
    text_section("learning", "Student Learning Outcomes")

# ===================== CHAPTER 2 =====================

with tabs[3]:
    st.header("Chapter 2 Planning Analytics")

    a, b = st.columns(2)
    with a:
        donut("participate", "Future Participation")
    with b:
        donut("leadership", "Leadership Interest")

    bar(multi_counts("additions"), "Most Requested Chapter 2 Features", "#169B78")
    text_section("idea", "Innovative Ideas for Chapter 2")

# ===================== STUDENT FEEDBACK =====================

with tabs[4]:
    st.header("Student Voices")
    text_section("message", "Messages for Organising Team")
    text_section("appreciation", "Special Appreciation & Suggestions")

# ===================== DUPLICATES =====================

# Duplicate report (poore raw data par, filters se independent)
rep = raw[in_group].copy()
identity_cols = [C[k] for k in ["email", "name", "roll", "course", "timestamp", "experience"] if C[k]]
if not rep.empty:
    rep["Duplicate Group"] = pd.factorize(dup_key[in_group])[0] + 1
    rep["Times Submitted"] = dup_key[in_group].map(dup_key[in_group].value_counts()).values
    rep["Status"] = np.where(removed_mask[in_group], "Removed", "Kept")
    rep.insert(0, "Sheet Row", rep.index + 2)  # Google Sheet ki actual row number
    rep = rep.sort_values(["Duplicate Group", "Sheet Row"], kind="stable")

report_cols = ["Duplicate Group", "Sheet Row", "Status", "Times Submitted"] + identity_cols
dup_view = rep[report_cols].copy() if not rep.empty else pd.DataFrame(columns=report_cols)

private_cols = [C[k] for k in ["email", "name", "roll"] if C[k]]
if not show_identity:
    for pc in private_cols:
        if pc in dup_view.columns:
            dup_view[pc] = dup_view[pc].apply(lambda v: v if pd.isna(v) else mask_value(v))

# Repeated values per identity column
repeat_rows = []
for label, k in [("Email", "email"), ("Name", "name"), ("College Roll", "roll")]:
    col = C[k]
    if not col:
        continue
    vc = raw[col].dropna().astype(str).str.strip().str.lower().value_counts()
    vc = vc[vc > 1]
    for v, n in vc.items():
        repeat_rows.append({
            "Field": label,
            "Repeated Value": v if show_identity else mask_value(v),
            "Times Repeated": int(n),
        })
repeat_df = pd.DataFrame(repeat_rows, columns=["Field", "Repeated Value", "Times Repeated"])

with tabs[5]:
    st.header("🔁 Duplicate Records Analysis")
    st.caption(f"Duplicate pehchanne ka rule: **{key_label}** (same value = same student). "
               "Yeh analysis poore raw data par hota hai, filters se independent.")

    groups = int(rep["Duplicate Group"].nunique()) if not rep.empty else 0
    kpi_grid([
        ("📥", "Raw Records", raw_count, "Google Sheet me total", "#2864B4"),
        ("🔁", "Duplicate Groups", groups, "Repeated students", "#E49B42"),
        ("🗑️", "Extra Copies Removed", dups_removed, f"Kept: {keep_choice}", "#DC6470"),
        ("✅", "Unique Records", raw_count - dups_removed, "Final clean data", "#169B78"),
    ])

    if rep.empty:
        st.success("🎉 Koi duplicate record nahi mila. Data bilkul clean hai!")
    else:
        a, b = st.columns([1, 2])
        with a:
            fig = px.pie(
                names=["Unique", "Duplicate copies"],
                values=[raw_count - dups_removed, dups_removed],
                hole=0.62, color_discrete_sequence=["#169B78", "#DC6470"],
            )
            fig.update_traces(textinfo="percent+label", textposition="inside",
                              marker=dict(line=dict(color="white", width=2)))
            style_fig(fig, "Unique vs Duplicate", 380)
            fig.update_layout(showlegend=False)
            st.plotly_chart(fig, width="stretch", key=uid())
        with b:
            if not repeat_df.empty:
                top = repeat_df.sort_values("Times Repeated", ascending=False).head(12)
                top = top.assign(Label=top["Field"] + ": " + top["Repeated Value"].astype(str))
                fig = px.bar(top, x="Times Repeated", y="Label", orientation="h",
                             text="Times Repeated", color_discrete_sequence=["#DC6470"])
                fig.update_traces(textposition="outside", cliponaxis=False)
                style_fig(fig, "Sabse zyada baar repeat hone wali values", 380)
                fig.update_layout(yaxis=dict(categoryorder="total ascending", title=None), xaxis_title=None)
                st.plotly_chart(fig, width="stretch", key=uid())

        st.subheader("Kaun si values duplicate hain")
        if not repeat_df.empty:
            st.dataframe(
                repeat_df.sort_values(["Field", "Times Repeated"], ascending=[True, False]),
                width="stretch", hide_index=True,
            )
        st.caption("⚠️ Name me same naam wale alag students bhi aa sakte hain; "
                   "asli duplicate rule upar bataye gaye key par chalta hai.")

        st.subheader("Duplicate groups ki poori detail")
        st.markdown('<span class="badge-green">✅ Kept = rakha gaya</span> &nbsp; '
                    '<span class="badge-red">❌ Removed = hata diya gaya</span>',
                    unsafe_allow_html=True)

        def color_rows(r):
            bg = "#FDECEC" if r["Status"] == "Removed" else "#E8F7F0"
            return [f"background-color:{bg};color:#1E293B"] * len(r)

        st.dataframe(dup_view.style.apply(color_rows, axis=1), width="stretch", hide_index=True)

        st.download_button(
            "📥 Download Duplicate Report (CSV)",
            dup_view.fillna("NaN").to_csv(index=False).encode("utf-8-sig"),
            "Youth_Parliament_Duplicates.csv",
            "text/csv",
            width="stretch",
        )

# ===================== REPORTS =====================

with tabs[6]:
    st.header("Data Management & Reports")

    a, b, c = st.columns(3)
    a.metric("Total Records", N)
    b.metric("Columns", len(df.columns) - (1 if "_date" in df.columns else 0))
    c.metric("Missing Cells", int(df.drop(columns=["_date"], errors="ignore").isna().sum().sum()))

    if empty_columns:
        st.warning(f"Yeh columns bilkul khaali hain, inme 'NaN' fill kiya gaya hai: "
                   f"{', '.join(empty_columns)}")

    st.subheader("Filtered Dataset (khaali values = NaN)")

    safe_df = df.drop(columns=private_cols + ["_date"], errors="ignore")
    # Missing / poori khaali columns me "NaN" fill (display + export ke liye)
    safe_df = safe_df.astype(object).where(safe_df.notna(), "NaN")

    st.dataframe(safe_df, width="stretch")

    st.subheader("Download Reports")

    st.download_button(
        "📥 Download CSV",
        safe_df.to_csv(index=False).encode("utf-8-sig"),
        "Youth_Parliament_Report.csv",
        "text/csv",
        width="stretch",
    )

    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        safe_df.to_excel(writer, index=False, sheet_name="Feedback")

        for key in ["experience", "organisation", "confidence", "opinions",
                    "duration", "participate", "leadership"]:
            data = get_counts(key)
            if not data.empty:
                data.to_frame("Responses").to_excel(writer, sheet_name=key[:31])

        for key in ["skills", "additions"]:
            data = multi_counts(key)
            if not data.empty:
                data.to_frame("Responses").to_excel(writer, sheet_name=key.title())

        if not dup_view.empty:
            dup_export = dup_view.copy()
            for pc in private_cols:  # export me identity hamesha masked
                if pc in dup_export.columns:
                    dup_export[pc] = dup_export[pc].apply(
                        lambda v: v if pd.isna(v) or str(v).endswith("***") or "***@" in str(v) else mask_value(v)
                    )
            dup_export.fillna("NaN").to_excel(writer, index=False, sheet_name="Duplicates")

    st.download_button(
        "📊 Download Complete Excel Report",
        buffer.getvalue(),
        "Youth_Parliament_Analytics.xlsx",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        width="stretch",
    )

# ===================== FOOTER =====================

st.divider()
st.markdown("""
<div style="text-align:center;padding:25px;color:#718096">
<b>YOUTH PARLIAMENT | IMPACT ANALYTICS</b><br>
Python • Streamlit • Pandas • Plotly<br>
Student Feedback &amp; Performance Dashboard
</div>
""", unsafe_allow_html=True)
