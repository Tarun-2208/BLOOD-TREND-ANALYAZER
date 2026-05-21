"""
🩸 Blood Report Trend Analyzer — Streamlit Dashboard
Upload blood report PDFs → extract values → plot trends → flag clinical concerns.
Premium design with dark theme, interactive Plotly charts, and clinical alerts.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
import os
import glob

from extractor import BloodReportExtractor
from normalizer import ParameterNormalizer
from analyzer import TrendAnalyzer
from reference_ranges import REFERENCE_RANGES


# ── Page config ─────────────────────────────────────────────────────
st.set_page_config(
    page_title="Blood Report Trend Analyzer",
    page_icon="🩸",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS - Green Terminal Theme ──────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Courier+Prime:wght@400;700&family=Share+Tech+Mono&display=swap');

    .stApp {
        background-color: #000000 !important;
        font-family: 'Courier Prime', 'Courier New', monospace;
        color: #00ff00 !important;
    }

    /* Override all text colors */
    .stApp, .stApp * {
        color: #00ff00 !important;
    }

    /* Header styling */
    .main-header {
        background: #000000;
        padding: 2rem 2.5rem;
        border-radius: 8px;
        margin-bottom: 2rem;
        border: 2px solid #00ff00;
        box-shadow: 0 0 20px rgba(0,255,0,0.3);
    }

    .main-header h1 {
        color: #00ff00 !important;
        font-size: 2.2rem;
        font-weight: 700;
        margin-bottom: 0.5rem;
        letter-spacing: 2px;
        text-shadow: 0 0 10px rgba(0,255,0,0.8);
        font-family: 'Share Tech Mono', monospace;
    }

    .main-header p {
        color: #00ff00 !important;
        font-size: 1rem;
        margin: 0;
        opacity: 0.8;
    }

    /* Status cards */
    .metric-card {
        background: #000000;
        border: 2px solid #00ff00;
        border-radius: 8px;
        padding: 1.5rem;
        text-align: center;
        box-shadow: 0 0 15px rgba(0,255,0,0.3);
        transition: all 0.3s ease;
    }

    .metric-card:hover {
        box-shadow: 0 0 25px rgba(0,255,0,0.6);
        border-color: #00ff00;
    }

    .metric-value {
        font-size: 2.5rem;
        font-weight: 700;
        color: #00ff00 !important;
        line-height: 1.2;
        text-shadow: 0 0 10px rgba(0,255,0,0.8);
    }

    .metric-label {
        color: #00ff00 !important;
        font-size: 0.95rem;
        margin-top: 0.5rem;
        text-transform: uppercase;
        letter-spacing: 2px;
        font-weight: 600;
        opacity: 0.8;
    }

    /* Alert cards */
    .alert-critical {
        background: #000000;
        border-left: 5px solid #00ff00;
        border: 2px solid #00ff00;
        border-radius: 8px;
        padding: 1.2rem 1.5rem;
        margin-bottom: 1rem;
        color: #00ff00 !important;
        font-weight: 600;
        font-size: 1rem;
        box-shadow: 0 0 15px rgba(0,255,0,0.3);
    }

    .alert-warning {
        background: #000000;
        border-left: 5px solid #00ff00;
        border: 2px solid #00ff00;
        border-radius: 8px;
        padding: 1.2rem 1.5rem;
        margin-bottom: 1rem;
        color: #00ff00 !important;
        font-weight: 600;
        font-size: 1rem;
        box-shadow: 0 0 15px rgba(0,255,0,0.3);
    }

    .alert-normal {
        background: #000000;
        border-left: 5px solid #00ff00;
        border: 2px solid #00ff00;
        border-radius: 8px;
        padding: 1.2rem 1.5rem;
        margin-bottom: 1rem;
        color: #00ff00 !important;
        font-weight: 600;
        font-size: 1rem;
        box-shadow: 0 0 15px rgba(0,255,0,0.3);
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: #000000 !important;
        border-right: 2px solid #00ff00;
    }

    section[data-testid="stSidebar"] * {
        color: #00ff00 !important;
    }

    /* Divider */
    .custom-divider {
        height: 2px;
        background: #00ff00;
        margin: 2rem 0;
        border: none;
        box-shadow: 0 0 10px rgba(0,255,0,0.5);
    }

    /* Buttons */
    .stButton button {
        background-color: #000000 !important;
        color: #00ff00 !important;
        border: 2px solid #00ff00 !important;
        font-family: 'Courier Prime', monospace !important;
        font-weight: 700 !important;
        box-shadow: 0 0 10px rgba(0,255,0,0.3) !important;
    }

    .stButton button:hover {
        box-shadow: 0 0 20px rgba(0,255,0,0.6) !important;
    }

    /* Input fields */
    .stTextInput input, .stSelectbox select {
        background-color: #000000 !important;
        color: #00ff00 !important;
        border: 2px solid #00ff00 !important;
    }

    /* Checkboxes and radio buttons */
    .stCheckbox, .stRadio {
        color: #00ff00 !important;
    }

    /* DataFrames */
    .stDataFrame {
        border: 2px solid #00ff00;
        border-radius: 8px;
        overflow: hidden;
    }

    /* File uploader */
    .stFileUploader {
        background-color: #000000 !important;
        border: 2px solid #00ff00 !important;
        border-radius: 8px;
    }

    /* Progress bar */
    .stProgress > div > div {
        background-color: #00ff00 !important;
    }

    /* Expander */
    .streamlit-expanderHeader {
        background-color: #000000 !important;
        color: #00ff00 !important;
        border: 1px solid #00ff00 !important;
    }

    /* Markdown text */
    .stMarkdown {
        color: #00ff00 !important;
    }

    /* Metrics */
    [data-testid="stMetricValue"] {
        color: #00ff00 !important;
    }

    [data-testid="stMetricLabel"] {
        color: #00ff00 !important;
    }
</style>
""", unsafe_allow_html=True)


# ── Initialize components ───────────────────────────────────────────
@st.cache_resource
def init_components():
    return BloodReportExtractor(), ParameterNormalizer(), TrendAnalyzer()


extractor, normalizer, analyzer = init_components()


# ── Header ──────────────────────────────────────────────────────────
st.markdown("""
<div class="main-header">
    <h1>🩸 Blood Report Trend Analyzer</h1>
    <p>Upload multiple blood report PDFs → Extract values → Track longitudinal trends → Flag clinically significant changes</p>
</div>
""", unsafe_allow_html=True)


# ── Sidebar ─────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Settings")
    st.markdown("---")

    analysis_mode = st.radio(
        "Analysis Mode",
        ["📁 Upload PDFs", "📂 Use Synthetic Data"],
        index=0,
    )

    st.markdown("---")
    st.markdown("### 📋 Report Types")
    show_cbc = st.checkbox("Complete Blood Count", value=True)
    show_thyroid = st.checkbox("Thyroid Panel", value=True)
    show_lipid = st.checkbox("Lipid Profile", value=True)
    show_liver = st.checkbox("Liver Function", value=True)
    show_diabetes = st.checkbox("Diabetes / HbA1c", value=True)

    st.markdown("---")
    st.markdown("### 📊 Chart Options")
    show_ref_bands = st.checkbox("Show Reference Ranges", value=True)
    show_trend_line = st.checkbox("Show Trend Lines", value=True)
    chart_height = st.slider("Chart Height", 300, 600, 400)

    st.markdown("---")
    st.markdown(
        "<div style='text-align:center; color:#666; font-size:0.8rem;'>"
        "Built with ❤️ using Streamlit + Plotly<br>"
        "spaCy NER • pdfplumber • Pandas"
        "</div>",
        unsafe_allow_html=True,
    )


# ── Main content ────────────────────────────────────────────────────

def process_reports(uploaded_files=None, synthetic_dir=None):
    """Process uploaded PDFs or synthetic reports."""
    reports = []

    if uploaded_files:
        with st.spinner("🔬 Extracting data from PDFs..."):
            progress = st.progress(0)
            status_text = st.empty()
            
            for i, uploaded_file in enumerate(uploaded_files):
                temp_path = Path(f"temp_{uploaded_file.name}")
                temp_path.write_bytes(uploaded_file.read())

                status_text.text(f"📄 Processing: {uploaded_file.name}")
                report = extractor.extract_from_pdf(str(temp_path))
                
                # Show extraction details
                date_str = report['date'].strftime('%d %b %Y') if report['date'] else '❌ NO DATE FOUND'
                param_count = len(report['parameters'])
                st.info(f"✓ {uploaded_file.name}: Date={date_str}, Parameters={param_count}")
                
                report['parameters'] = normalizer.normalize(report['parameters'])
                reports.append(report)

                temp_path.unlink()
                progress.progress((i + 1) / len(uploaded_files))
            
            status_text.empty()
            progress.empty()

    elif synthetic_dir:
        pdf_files = sorted(glob.glob(os.path.join(synthetic_dir, "*.pdf")))
        if not pdf_files:
            st.warning("No PDF files found in synthetic_reports/")
            return []

        with st.spinner(f"🔬 Processing {len(pdf_files)} synthetic reports..."):
            progress = st.progress(0)
            for i, pdf_path in enumerate(pdf_files):
                report = extractor.extract_from_pdf(pdf_path)
                report['parameters'] = normalizer.normalize(report['parameters'])
                reports.append(report)
                progress.progress((i + 1) / len(pdf_files))
            progress.empty()

    return reports


def display_summary_cards(df, flags):
    """Display summary metric cards."""
    cols = st.columns(4)

    n_params = df['parameter'].nunique() if not df.empty else 0
    n_reports = df['source_file'].nunique() if 'source_file' in df.columns and not df.empty else 0
    n_alerts = sum(1 for f in flags if f['severity'] == 'alert')
    n_warnings = sum(1 for f in flags if f['severity'] == 'warning')

    with cols[0]:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{n_reports}</div>
            <div class="metric-label">Reports Analyzed</div>
        </div>
        """, unsafe_allow_html=True)

    with cols[1]:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{n_params}</div>
            <div class="metric-label">Parameters Tracked</div>
        </div>
        """, unsafe_allow_html=True)

    with cols[2]:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value" style="background: linear-gradient(135deg, #e94560, #c0392b);
                -webkit-background-clip: text; -webkit-text-fill-color: transparent;">{n_alerts}</div>
            <div class="metric-label">Critical Alerts</div>
        </div>
        """, unsafe_allow_html=True)

    with cols[3]:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value" style="background: linear-gradient(135deg, #f39c12, #e67e22);
                -webkit-background-clip: text; -webkit-text-fill-color: transparent;">{n_warnings}</div>
            <div class="metric-label">Warnings</div>
        </div>
        """, unsafe_allow_html=True)


def display_alerts(flags):
    """Display clinical alerts with severity-coded cards."""
    if not flags:
        st.markdown("""
        <div class="alert-normal">
            ✅ <b>All Clear</b> — No significant clinical alerts detected.
        </div>
        """, unsafe_allow_html=True)
        return

    st.markdown("### ⚠️ Clinical Alerts")
    st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)

    for flag in flags:
        if flag['severity'] == 'alert':
            st.markdown(f"""
            <div class="alert-critical">
                🔴 <b>ALERT</b> — {flag['message']}
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="alert-warning">
                🟡 <b>WARNING</b> — {flag['message']}
            </div>
            """, unsafe_allow_html=True)


def create_trend_chart(param, param_df, show_ref=True, show_trend=True, height=400):
    """Create an interactive Plotly trend chart for a parameter."""
    ref = REFERENCE_RANGES.get(param, {})
    display_name = ref.get('description', param.replace('_', ' ').title())
    unit = param_df.iloc[0]['unit'] if len(param_df) > 0 else ''

    # Ensure dates are properly sorted and formatted
    param_df = param_df.copy()
    param_df['date'] = pd.to_datetime(param_df['date'])
    param_df = param_df.sort_values('date')

    fig = go.Figure()

    # Reference range band - Green theme
    if show_ref and 'normal' in ref:
        low, high = ref['normal']
        fig.add_hrect(
            y0=low, y1=high,
            fillcolor="rgba(0,255,0,0.15)",
            line=dict(width=2, color="rgba(0,255,0,0.5)", dash="dot"),
            annotation_text="NORMAL RANGE",
            annotation_position="top left",
            annotation_font_size=12,
            annotation_font_color="#00ff00",
            annotation_font=dict(family="Courier Prime, monospace", size=12),
        )

        # Warning bands
        warning_low = ref.get('warning_low')
        warning_high = ref.get('warning_high')
        if warning_low is not None:
            fig.add_hrect(
                y0=warning_low, y1=low,
                fillcolor="rgba(0,255,0,0.08)",
                line_width=0,
            )
        if warning_high is not None:
            fig.add_hrect(
                y0=high, y1=warning_high,
                fillcolor="rgba(0,255,0,0.08)",
                line_width=0,
            )

    # Data points with green color coding
    point_colors = []
    point_symbols = []
    for _, row in param_df.iterrows():
        status = row.get('status', 'unknown')
        if status == 'critical':
            point_colors.append('#00ff00')  # Bright green
            point_symbols.append('diamond')
        elif status in ('warning', 'borderline'):
            point_colors.append('#00cc00')  # Medium green
            point_symbols.append('square')
        else:
            point_colors.append('#00ff00')  # Bright green
            point_symbols.append('circle')

    # Main data line - Green
    fig.add_trace(go.Scatter(
        x=param_df['date'],
        y=param_df['value'],
        mode='lines+markers',
        name=display_name,
        line=dict(width=3.5, color='#00ff00'),  # Bright green line
        marker=dict(
            size=14,
            color=point_colors,
            line=dict(width=3, color='#000000'),  # Black border
            symbol=point_symbols,
        ),
        hovertemplate=(
            f"<b style='color:#00ff00; font-size:14px'>{display_name}</b><br>"
            "<b style='color:#00ff00'>DATE:</b> <span style='color:#00ff00'>%{x|%d %b %Y}</span><br>"
            f"<b style='color:#00ff00'>VALUE:</b> <span style='color:#00ff00'>%{{y:.2f}} {unit}</span><br>"
            "<extra></extra>"
        ),
    ))

    # Trend line (linear regression) - Green
    if show_trend and len(param_df) >= 3:
        x_numeric = np.arange(len(param_df))
        y_values = param_df['value'].values
        try:
            slope, intercept = np.polyfit(x_numeric, y_values, 1)
            trend_y = slope * x_numeric + intercept
            
            # Determine trend direction
            if abs(slope) > 0.01:  # Only show trend if significant
                trend_color = '#00ff00'
                trend_label = '↑ INCREASING' if slope > 0 else '↓ DECREASING'
                
                fig.add_trace(go.Scatter(
                    x=param_df['date'],
                    y=trend_y,
                    mode='lines',
                    name=trend_label,
                    line=dict(width=2.5, dash='dash', color=trend_color),
                    hovertemplate=(
                        f"<b style='color:#00ff00'>{trend_label}</b><br>"
                        "<b style='color:#00ff00'>PREDICTED:</b> <span style='color:#00ff00'>%{y:.2f}</span><br>"
                        "<extra></extra>"
                    ),
                ))
        except Exception:
            pass

    fig.update_layout(
        title=dict(
            text=f"<b style='color:#00ff00; font-size:20px'>{display_name.upper()}</b>",
            font=dict(size=20, color='#00ff00', family="Courier Prime, monospace"),
            x=0.02,
        ),
        xaxis=dict(
            title=dict(text="<b style='color:#00ff00'>DATE</b>", font=dict(color='#00ff00', size=15)),
            gridcolor='rgba(0,255,0,0.2)',
            showgrid=True,
            tickfont=dict(color='#00ff00', size=13, family="Courier Prime, monospace"),
            tickformat='%d %b<br>%Y',
            dtick='M1',
        ),
        yaxis=dict(
            title=dict(text=f"<b style='color:#00ff00'>{display_name.upper()} ({unit})</b>", font=dict(color='#00ff00', size=15)),
            gridcolor='rgba(0,255,0,0.2)',
            showgrid=True,
            tickfont=dict(color='#00ff00', size=13, family="Courier Prime, monospace"),
        ),
        height=height,
        hovermode='x unified',
        plot_bgcolor='#000000',
        paper_bgcolor='#000000',
        font=dict(color='#00ff00', family="Courier Prime, monospace"),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            font=dict(color='#00ff00', size=13),
            bgcolor='rgba(0,0,0,0.9)',
            bordercolor='#00ff00',
            borderwidth=2,
        ),
        margin=dict(l=70, r=30, t=70, b=60),
    )

    return fig


def display_patient_summary(df, stats):
    """Display a patient summary card with key vitals."""
    st.markdown("### 🏥 Patient Summary")
    st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)

    # Group parameters by category
    categories = {
        "🩸 Blood Count": ['hemoglobin', 'rbc_count', 'wbc_count', 'platelet_count', 'hematocrit'],
        "🦋 Thyroid": ['tsh', 't3', 't4', 'free_t3', 'free_t4'],
        "💛 Lipids": ['total_cholesterol', 'ldl_cholesterol', 'hdl_cholesterol', 'triglycerides'],
        "🟤 Liver": ['sgot_ast', 'sgpt_alt', 'total_bilirubin', 'albumin'],
        "🍬 Diabetes": ['fasting_glucose', 'pp_glucose', 'hba1c'],
        "🫘 Kidney": ['serum_creatinine', 'blood_urea', 'uric_acid'],
        "💊 Vitamins": ['vitamin_d', 'vitamin_b12', 'ferritin'],
    }

    for cat_name, cat_params in categories.items():
        available = [p for p in cat_params if p in stats]
        if not available:
            continue

        with st.expander(f"{cat_name}", expanded=True):
            cols = st.columns(min(len(available), 4))
            for i, param in enumerate(available):
                s = stats[param]
                with cols[i % len(cols)]:
                    status_icon = {
                        'normal': '🟢', 'borderline': '🟡',
                        'warning': '🟠', 'critical': '🔴', 'unknown': '⚪'
                    }.get(s['latest_status'], '⚪')

                    st.metric(
                        label=f"{status_icon} {s['display_name']}",
                        value=f"{s['latest']} {s['unit']}",
                        delta=f"Range: {s['min']} - {s['max']}" if s['count'] > 1 else None,
                    )


# ── Main Flow ───────────────────────────────────────────────────────
reports = None

if analysis_mode == "📁 Upload PDFs":
    uploaded_files = st.file_uploader(
        "📤 Upload Blood Report PDFs",
        type=['pdf'],
        accept_multiple_files=True,
        help="Upload one or more blood report PDFs for analysis",
    )

    if uploaded_files:
        reports = process_reports(uploaded_files=uploaded_files)
        if not reports:
            st.error("❌ No data could be extracted from the uploaded files. Please check if the PDFs contain valid blood report data.")
        elif not any(r.get('parameters') for r in reports):
            st.error("❌ No parameters could be extracted from the reports. The PDFs may not be in a supported format.")
        else:
            st.info(f"📊 Extracted data from {len(reports)} report(s) with {sum(len(r.get('parameters', [])) for r in reports)} total parameters")

elif analysis_mode == "📂 Use Synthetic Data":
    synthetic_dir = Path("synthetic_reports")
    if synthetic_dir.exists() and any(synthetic_dir.glob("*.pdf")):
        st.info(f"📂 Found {len(list(synthetic_dir.glob('*.pdf')))} synthetic reports in `synthetic_reports/`")
        if st.button("🔬 Analyze Synthetic Reports", type="primary"):
            reports = process_reports(synthetic_dir=str(synthetic_dir))
    else:
        st.warning(
            "No synthetic reports found. Run `python generate_synthetic.py` first to generate test data."
        )

if reports:
    st.success(f"✅ Successfully processed **{len(reports)}** reports!")

    # Analyze
    df = analyzer.analyze(reports)
    
    if df.empty:
        st.error("❌ No data available for analysis. The DataFrame is empty.")
        st.stop()
    
    st.info(f"📊 DataFrame created with {len(df)} rows and {len(df['parameter'].unique())} unique parameters")
    
    flags = analyzer.flag_trends(df)
    stats = analyzer.get_summary_stats(df)

    # Summary cards
    display_summary_cards(df, flags)

    st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)

    # Patient summary
    display_patient_summary(df, stats)

    st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)

    # Clinical alerts
    display_alerts(flags)

    st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)

    # Trend charts
    st.markdown("### 📈 Longitudinal Trend Charts")

    # Category filter
    param_categories = {
        "cbc": ['hemoglobin', 'rbc_count', 'wbc_count', 'platelet_count', 'hematocrit',
                'mcv', 'mch', 'mchc', 'rdw', 'neutrophils', 'lymphocytes',
                'monocytes', 'eosinophils', 'basophils', 'esr'],
        "thyroid": ['tsh', 't3', 't4', 'free_t3', 'free_t4'],
        "lipid": ['total_cholesterol', 'ldl_cholesterol', 'hdl_cholesterol',
                  'triglycerides', 'vldl_cholesterol', 'cholesterol_hdl_ratio'],
        "liver": ['sgot_ast', 'sgpt_alt', 'alkaline_phosphatase', 'total_bilirubin',
                  'direct_bilirubin', 'total_protein', 'albumin', 'globulin', 'ag_ratio', 'ggt'],
        "diabetes": ['fasting_glucose', 'pp_glucose', 'hba1c', 'random_glucose'],
    }

    # Filter parameters
    active_categories = []
    if show_cbc: active_categories.append("cbc")
    if show_thyroid: active_categories.append("thyroid")
    if show_lipid: active_categories.append("lipid")
    if show_liver: active_categories.append("liver")
    if show_diabetes: active_categories.append("diabetes")

    active_params = set()
    for cat in active_categories:
        active_params.update(param_categories.get(cat, []))

    available_params = [p for p in df['parameter'].unique() if p in active_params]

    if available_params:
        # Create charts in 2-column layout
        for i in range(0, len(available_params), 2):
            cols = st.columns(2)
            for j, col in enumerate(cols):
                idx = i + j
                if idx >= len(available_params):
                    break
                param = available_params[idx]
                param_df = df[df['parameter'] == param].sort_values('date')
                if len(param_df) > 0:
                    fig = create_trend_chart(
                        param, param_df,
                        show_ref=show_ref_bands,
                        show_trend=show_trend_line,
                        height=chart_height,
                    )
                    with col:
                        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No parameters available for the selected categories.")

    st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)

    # Data summary table
    st.markdown("### 📊 Complete Data Summary")

    display_df = df.copy()
    # Ensure date column is datetime before using .dt accessor
    display_df['date'] = pd.to_datetime(display_df['date'])
    display_df['date'] = display_df['date'].dt.strftime('%d %b %Y')  # Format: 09 Feb 2024

    # Color code status
    def style_status(val):
        colors_map = {
            'normal': 'background-color: rgba(46,213,115,0.3); color: #ffffff; font-weight: 600',
            'borderline': 'background-color: rgba(255,165,2,0.3); color: #ffffff; font-weight: 600',
            'warning': 'background-color: rgba(255,165,2,0.3); color: #ffffff; font-weight: 600',
            'critical': 'background-color: rgba(255,75,87,0.3); color: #ffffff; font-weight: 600',
            'unknown': 'background-color: rgba(128,128,128,0.2); color: #ffffff; font-weight: 600',
        }
        return colors_map.get(val, '')

    # Show dataframe
    st.dataframe(
        display_df[['date', 'parameter', 'value', 'unit', 'status']].rename(columns={
            'date': 'Date',
            'parameter': 'Parameter',
            'value': 'Value',
            'unit': 'Unit',
            'status': 'Status',
        }),
        use_container_width=True,
        height=500,
    )

else:
    # Landing page when no data is loaded
    st.markdown("""
    <div style='text-align: center; padding: 3rem 1rem;'>
        <div style='font-size: 5rem; margin-bottom: 1rem;'>🔬</div>
        <h2 style='color: #e8e8e8; margin-bottom: 1rem;'>Upload Blood Reports to Begin</h2>
        <p style='color: #a0aec0; font-size: 1.1rem; max-width: 600px; margin: 0 auto;'>
            Upload one or more blood report PDFs to extract lab values,
            track trends over time, and receive clinical alerts for
            parameters that need attention.
        </p>
        <div style='margin-top: 2rem; display: grid; grid-template-columns: repeat(3, 1fr); gap: 1rem; max-width: 700px; margin: 2rem auto;'>
            <div style='background: linear-gradient(135deg, #1a1a2e, #16213e); padding: 1.5rem; border-radius: 12px; border: 1px solid rgba(255,255,255,0.05);'>
                <div style='font-size: 2rem; margin-bottom: 0.5rem;'>📄</div>
                <div style='color: #4ecdc4; font-weight: 600;'>Extract</div>
                <div style='color: #a0aec0; font-size: 0.85rem;'>Parse lab values from PDFs</div>
            </div>
            <div style='background: linear-gradient(135deg, #1a1a2e, #16213e); padding: 1.5rem; border-radius: 12px; border: 1px solid rgba(255,255,255,0.05);'>
                <div style='font-size: 2rem; margin-bottom: 0.5rem;'>📈</div>
                <div style='color: #4ecdc4; font-weight: 600;'>Analyze</div>
                <div style='color: #a0aec0; font-size: 0.85rem;'>Track trends over time</div>
            </div>
            <div style='background: linear-gradient(135deg, #1a1a2e, #16213e); padding: 1.5rem; border-radius: 12px; border: 1px solid rgba(255,255,255,0.05);'>
                <div style='font-size: 2rem; margin-bottom: 0.5rem;'>⚠️</div>
                <div style='color: #4ecdc4; font-weight: 600;'>Alert</div>
                <div style='color: #a0aec0; font-size: 0.85rem;'>Flag clinical concerns</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("##### ✨ Supported Report Types")
    cols = st.columns(5)
    types = [
        ("🩸", "CBC", "Complete Blood Count"),
        ("🦋", "Thyroid", "TSH, T3, T4"),
        ("💛", "Lipid", "Cholesterol, TG"),
        ("🟤", "Liver", "ALT, AST, Bilirubin"),
        ("🍬", "HbA1c", "Diabetes Panel"),
    ]
    for col, (icon, name, desc) in zip(cols, types):
        with col:
            st.markdown(f"""
            <div style='text-align:center; padding:1rem;
                background: linear-gradient(135deg, #1a1a2e, #16213e);
                border-radius:12px; border: 1px solid rgba(255,255,255,0.05);'>
                <div style='font-size:2rem;'>{icon}</div>
                <div style='color:#4ecdc4; font-weight:600; margin-top:0.3rem;'>{name}</div>
                <div style='color:#a0aec0; font-size:0.8rem;'>{desc}</div>
            </div>
            """, unsafe_allow_html=True)
