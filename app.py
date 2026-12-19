
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
from collections import Counter
import re
import io

st.set_page_config(
    page_title="Youth Parliament Analytics",
    page_icon="🏛️",
    layout="wide"
)

# ===================== DESIGN =====================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html,body,[class*="css"] {
    font-family: Inter,sans-serif;
}
.stApp {background:#F3F6FB;}
.block-container {padding-top:1.5rem;max-width:1500px;}

[data-testid="stSidebar"] {
    background:#14243D;
}
[data-testid="stSidebar"] * {color:white;}

[data-testid="stMetric"] {
    background:white;
    padding:20px;
    border-radius:14px;
    border:1px solid #E5EAF2;
    box-shadow:0 4px 14px rgba(0,0,0,.04);
}
[data-testid="stMetricValue"] {
    color:#1E4779;
    font-weight:800;
}
.hero {
    background:linear-gradient(120deg,#14243D,#2864B4);
    padding:32px;
    border-radius:18px;
    color:white;
    margin-bottom:25px;
}
.hero h1 {color:white;font-size:34px;}
.hero p {color:#D9E8FA;}
.section {
    color:#2864B4;
    font-size:12px;
    font-weight:800;
    letter-spacing:2px;
}


/* ===== FIXED INPUT AND UPLOADER THEME ===== */

/* Main content input backgrounds */
.stApp input,
.stApp textarea,
.stApp [data-baseweb="select"] > div {
    background-color: #FFFFFF !important;
    color: #1E293B !important;
    border-color: #CBD5E1 !important;
}

/* File uploader */
[data-testid="stFileUploader"] {
    background: #FFFFFF !important;
    border: 2px dashed #2864B4 !important;
    border-radius: 12px !important;
    padding: 14px !important;
}

[data-testid="stFileUploader"] section {
    background: #FFFFFF !important;
    color: #1E293B !important;
}

[data-testid="stFileUploader"] label,
[data-testid="stFileUploader"] span,
[data-testid="stFileUploader"] small,
[data-testid="stFileUploader"] button {
    color: #1E293B !important;
}

[data-testid="stFileUploader"] button {
    background: #2864B4 !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 8px !important;
}

/* Date picker */
[data-testid="stDateInput"] input {
    background: #FFFFFF !important;
    color: #1E293B !important;
    border: 1px solid #CBD5E1 !important;
}

/* Calendar popup */
[data-baseweb="calendar"] {
    background: #FFFFFF !important;
    color: #1E293B !important;
}

[data-baseweb="calendar"] * {
    color: #1E293B !important;
}

[data-baseweb="popover"] {
    background: #FFFFFF !important;
}

/* Select and multiselect dropdown */
[data-baseweb="popover"] ul {
    background: #FFFFFF !important;
}

[data-baseweb="menu"] {
    background: #FFFFFF !important;
    color: #1E293B !important;
}

/* Sidebar input readability */
[data-testid="stSidebar"] input {
    background: #FFFFFF !important;
    color: #1E293B !important;
}

/* Placeholder */
.stApp input::placeholder {
    color: #64748B !important;
}

/* Date picker calendar icon */
[data-testid="stDateInput"] button {
    color: #2864B4 !important;
}

/* Focus effect */
.stApp input:focus,
.stApp textarea:focus {
    border-color: #2864B4 !important;
    box-shadow: 0 0 0 2px rgba(40,100,180,.15) !important;
}


</style>
""", unsafe_allow_html=True)

# ===================== DATA LOADING =====================

FILE = Path(__file__).parent / "Youth_Parliament_Feedback.xlsx"

st.sidebar.markdown("# 🏛️ YOUTH PARLIAMENT")
st.sidebar.caption("IMPACT ANALYTICS PLATFORM")
st.sidebar.divider()

uploaded = st.sidebar.file_uploader(
    "Upload Excel / CSV",
    type=["xlsx","csv"]
)

try:
    if uploaded:
        if uploaded.name.endswith(".csv"):
            original = pd.read_csv(uploaded)
        else:
            original = pd.read_excel(uploaded)
    elif FILE.exists():
        original = pd.read_excel(FILE)
    else:
        st.error("Please upload your Excel file.")
        st.stop()
except Exception as e:
    st.error(f"File loading error: {e}")
    st.stop()

original.columns = original.columns.astype(str).str.strip()
original = original.dropna(how="all").dropna(axis=1, how="all")

for col in original.select_dtypes(include="object").columns:
    original[col] = original[col].replace(r"^\s*$", pd.NA, regex=True)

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
    "appreciation": "Any special appreciation"
}

def detect(hint):
    for col in original.columns:
        if hint.lower() in col.lower():
            return col
    return None

C = {k:detect(v) for k,v in COLUMN_HINTS.items()}

# ===================== FILTERS =====================

df = original.copy()

st.sidebar.subheader("📊 Data Filters")

if C["course"]:
    available = sorted(df[C["course"]].dropna().unique())
    selected = st.sidebar.multiselect(
        "Select Course",
        available,
        default=available
    )
    df = df[df[C["course"]].isin(selected)]

if C["timestamp"]:
    dates = pd.to_datetime(
        df[C["timestamp"]],
        errors="coerce",
        dayfirst=True
    )
    if dates.notna().any():
        df["_date"] = dates
        date_range = st.sidebar.date_input(
            "Date Range",
            value=(dates.min().date(),dates.max().date())
        )
        if isinstance(date_range,tuple) and len(date_range)==2:
            df = df[
                df["_date"].dt.date.between(
                    date_range[0],date_range[1]
                )
            ]

N = len(df)

# ===================== ANALYTICS =====================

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
        values.extend([
            x.strip() for x in re.split(r"[,;\n]",str(answer))
            if x.strip()
        ])
    return pd.Series(Counter(values)).sort_values(ascending=False)

def pct(value):
    return round(value/N*100,1) if N else 0

def donut(key,title):
    data = get_counts(key)
    if data.empty:
        st.info("No data available.")
        return
    fig = px.pie(
        names=data.index,
        values=data.values,
        hole=.65,
        color_discrete_sequence=[
            "#2864B4","#169B78","#E49B42",
            "#DC6470","#8665C5","#54A8C7"
        ]
    )
    fig.update_traces(
        textinfo="percent+label",
        textposition="outside"
    )
    fig.update_layout(
        title=title,
        height=400,
        template="plotly_white",
        margin=dict(t=60,b=30,l=20,r=20),
        showlegend=False
    )
    st.plotly_chart(fig,use_container_width=True)

def bar(data,title,color="#2864B4"):
    if data.empty:
        st.info("No data available.")
        return
    chart = data.rename_axis("Category").reset_index(name="Responses")
    fig = px.bar(
        chart,
        x="Responses",
        y="Category",
        orientation="h",
        text="Responses",
        color_discrete_sequence=[color]
    )
    fig.update_traces(textposition="outside")
    fig.update_layout(
        title=title,
        height=max(350,len(data)*45),
        template="plotly_white",
        yaxis=dict(categoryorder="total ascending")
    )
    st.plotly_chart(fig,use_container_width=True)

def text_section(key,title):
    st.subheader(title)
    col = C.get(key)
    if not col:
        st.info("Column not found.")
        return
    answers = df[col].dropna()
    if answers.empty:
        st.info("No responses.")
    for i,answer in enumerate(answers,1):
        with st.expander(f"Student Response {i}"):
            st.write(answer)

# ===================== HEADER =====================

st.markdown("""
<div class="hero">
    <div style="letter-spacing:2px;font-size:12px;color:#A8D0FF">
    STUDENT FEEDBACK & PERFORMANCE REPORT
    </div>
    <h1>🏛️ YOUTH PARLIAMENT</h1>
    <h3 style="color:#D9E8FA">Chapter 01 | Impact Analytics Dashboard</h3>
    <p>Student Satisfaction • Learning Outcomes • Future Planning</p>
</div>
""",unsafe_allow_html=True)

# ===================== KPI CARDS =====================

st.markdown('<div class="section">EXECUTIVE OVERVIEW</div>',
            unsafe_allow_html=True)
st.header("Performance at a Glance")

ratings = get_counts("experience")
positive = ratings.get("Excellent",0)+ratings.get("Very Good",0)
significant = 0

if C["confidence"]:
    significant = df[C["confidence"]].astype(str).str.contains(
        "significantly",case=False,na=False
    ).sum()

participation = 0
if C["participate"]:
    participation = df[C["participate"]].astype(
        str
    ).str.contains("definitely|yes",case=False,na=False).sum()

leadership = 0
if C["leadership"]:
    leadership = df[C["leadership"]].astype(
        str
    ).str.contains("yes",case=False,na=False).sum()

k1,k2,k3,k4 = st.columns(4)
k1.metric("Total Responses",N)
k2.metric("Positive Ratings",f"{pct(positive)}%")
k3.metric("Confidence Improved",f"{pct(significant)}%")
k4.metric("Chapter 2 Interest",f"{pct(participation)}%")

k1,k2,k3,k4 = st.columns(4)
k1.metric("Leadership Interest",f"{pct(leadership)}%")
k2.metric("Excellent Ratings",ratings.get("Excellent",0))
k3.metric("Very Good Ratings",ratings.get("Very Good",0))
k4.metric("Courses",df[C["course"]].nunique() if C["course"] else 0)

st.divider()

# ===================== NAVIGATION =====================

tabs = st.tabs([
    "📊 Overview",
    "⭐ Experience",
    "🎓 Skills & Learning",
    "🏛️ Chapter 2",
    "💬 Student Feedback",
    "📁 Reports"
])

# ===================== OVERVIEW =====================

with tabs[0]:
    st.header("Executive Analytics")

    a,b = st.columns(2)
    with a:
        donut("experience","Overall Experience")
    with b:
        donut("organisation","Event Organisation")

    a,b = st.columns(2)
    with a:
        donut("confidence","Public Speaking Confidence")
    with b:
        donut("opinions","Opportunity to Express Opinions")

    donut("duration","Event Duration Satisfaction")

    if C["course"]:
        bar(df[C["course"]].value_counts(),
            "Course-wise Participation")

    if C["timestamp"]:
        dates = pd.to_datetime(
            df[C["timestamp"]],errors="coerce",dayfirst=True
        ).dropna()
        if not dates.empty:
            timeline = dates.dt.date.value_counts().sort_index()
            fig = px.line(
                x=timeline.index,y=timeline.values,
                markers=True,
                labels={"x":"Date","y":"Responses"}
            )
            fig.update_traces(line_color="#2864B4",line_width=3)
            fig.update_layout(template="plotly_white",title="Response Timeline")
            st.plotly_chart(fig,use_container_width=True)

# ===================== EXPERIENCE =====================

with tabs[1]:
    st.header("Student Experience Analysis")

    a,b = st.columns(2)
    with a:
        donut("experience","Overall Satisfaction")
    with b:
        donut("organisation","Event Management")

    donut("duration","Duration Feedback")

    text_section("enjoyed","What Students Enjoyed Most")
    text_section("memorable","Memorable Moments")
    text_section("improve","Chapter 1 Improvement Suggestions")

# ===================== LEARNING =====================

with tabs[2]:
    st.header("Learning & Development")

    a,b = st.columns(2)
    with a:
        donut("confidence","Confidence Improvement")
    with b:
        donut("opinions","Freedom of Expression")

    bar(multi_counts("skills"),"Skills Developed","#8665C5")

    text_section("learning","Student Learning Outcomes")

# ===================== CHAPTER 2 =====================

with tabs[3]:
    st.header("Chapter 2 Planning Analytics")

    a,b = st.columns(2)
    with a:
        donut("participate","Future Participation")
    with b:
        donut("leadership","Leadership Interest")

    bar(
        multi_counts("additions"),
        "Most Requested Chapter 2 Features",
        "#169B78"
    )

    text_section("idea","Innovative Ideas for Chapter 2")

# ===================== STUDENT FEEDBACK =====================

with tabs[4]:
    st.header("Student Voices")

    text_section("message","Messages for Organising Team")
    text_section("appreciation","Special Appreciation & Suggestions")

# ===================== REPORTS =====================

with tabs[5]:
    st.header("Data Management & Reports")

    a,b,c = st.columns(3)
    a.metric("Total Records",N)
    b.metric("Columns",len(df.columns))
    c.metric("Missing Cells",int(df.isna().sum().sum()))

    st.subheader("Duplicate Submission Check")

    duplicates = 0
    if C["email"]:
        duplicates = int(df[C["email"]].dropna().duplicated().sum())
    elif C["name"] and C["course"]:
        duplicates = int(df.duplicated(
            subset=[C["name"],C["course"]]
        ).sum())

    st.metric("Potential Duplicate Records",duplicates)

    st.subheader("Filtered Dataset")

    private = [
        C[k] for k in ["email","name","roll"]
        if C[k]
    ]

    safe_df = df.drop(
        columns=private+["_date"],
        errors="ignore"
    )

    st.dataframe(safe_df,use_container_width=True)

    st.subheader("Download Reports")

    st.download_button(
        "📥 Download CSV",
        safe_df.to_csv(index=False).encode("utf-8-sig"),
        "Youth_Parliament_Report.csv",
        "text/csv",
        width="stretch"
    )

    buffer = io.BytesIO()

    with pd.ExcelWriter(buffer,engine="openpyxl") as writer:
        safe_df.to_excel(
            writer,index=False,sheet_name="Feedback"
        )

        for key in [
            "experience","organisation","confidence",
            "opinions","duration","participate","leadership"
        ]:
            data = get_counts(key)
            if not data.empty:
                data.to_frame("Responses").to_excel(
                    writer,sheet_name=key[:31]
                )

        for key in ["skills","additions"]:
            data = multi_counts(key)
            if not data.empty:
                data.to_frame("Responses").to_excel(
                    writer,sheet_name=key.title()
                )

    st.download_button(
        "📊 Download Complete Excel Report",
        buffer.getvalue(),
        "Youth_Parliament_Analytics.xlsx",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        width="stretch"
    )

# ===================== FOOTER =====================

st.divider()

st.markdown("""
<div style="text-align:center;padding:25px;color:#718096">
<b>YOUTH PARLIAMENT | IMPACT ANALYTICS</b><br>
Python • Streamlit • Pandas • Plotly<br>
Student Feedback & Performance Dashboard
</div>
""",unsafe_allow_html=True)
