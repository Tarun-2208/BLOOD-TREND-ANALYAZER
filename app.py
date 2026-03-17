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

# ── Custom CSS ──────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    .stApp {
        font-family: 'Inter', sans-serif;
    }

    /* Header styling */
    .main-header {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
        padding: 2rem 2.5rem;
        border-radius: 16px;
        margin-bottom: 2rem;
        border: 1px solid rgba(255,255,255,0.05);
        box-shadow: 0 8px 32px rgba(0,0,0,0.3);
    }

    .main-header h1 {
        color: #e94560;
        font-size: 2.2rem;
        font-weight: 700;
        margin-bottom: 0.3rem;
        letter-spacing: -0.5px;
    }

    .main-header p {
        color: #a0aec0;
        font-size: 1rem;
        margin: 0;
    }

    /* Status cards */
    .metric-card {
        background: linear-gradient(135deg, #1a1a2e, #16213e);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 12px;
        padding: 1.5rem;
        text-align: center;
        box-shadow: 0 4px 20px rgba(0,0,0,0.2);
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }

    .metric-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 30px rgba(0,0,0,0.3);
    }

    .metric-value {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #e94560, #f39c12);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        line-height: 1.2;
    }

    .metric-label {
        color: #a0aec0;
        font-size: 0.85rem;
        margin-top: 0.3rem;
        text-transform: uppercase;
        letter-spacing: 1px;
    }

    /* Alert cards */
    .alert-critical {
        background: linear-gradient(135deg, rgba(233,69,96,0.15), rgba(233,69,96,0.05));
        border-left: 4px solid #e94560;
        border-radius: 8px;
        padding: 1rem 1.2rem;
        margin-bottom: 0.8rem;
        color: #e8e8e8;
    }

    .alert-warning {
        background: linear-gradient(135deg, rgba(243,156,18,0.15), rgba(243,156,18,0.05));
        border-left: 4px solid #f39c12;
        border-radius: 8px;
        padding: 1rem 1.2rem;
        margin-bottom: 0.8rem;
        color: #e8e8e8;
    }

    .alert-normal {
        background: linear-gradient(135deg, rgba(39,174,96,0.15), rgba(39,174,96,0.05));
        border-left: 4px solid #27ae60;
        border-radius: 8px;
        padding: 1rem 1.2rem;
        margin-bottom: 0.8rem;
        color: #e8e8e8;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1a2e 0%, #16213e 100%);
    }

    /* Divider */
    .custom-divider {
        height: 2px;
        background: linear-gradient(90deg, transparent, #e94560, transparent);
        margin: 2rem 0;
        border: none;
    }

    /* Parameter category badge */
    .category-badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
        letter-spacing: 0.5px;
        text-transform: uppercase;
    }

    .stDataFrame {
        border-radius: 12px;
        overflow: hidden;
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
            for i, uploaded_file in enumerate(uploaded_files):
                temp_path = Path(f"temp_{uploaded_file.name}")
                temp_path.write_bytes(uploaded_file.read())

                report = extractor.extract_from_pdf(str(temp_path))
                report['parameters'] = normalizer.normalize(report['parameters'])
                reports.append(report)

                temp_path.unlink()
                progress.progress((i + 1) / len(uploaded_files))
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

    fig = go.Figure()

    # Reference range band
    if show_ref and 'normal' in ref:
        low, high = ref['normal']
        fig.add_hrect(
            y0=low, y1=high,
            fillcolor="rgba(39,174,96,0.12)",
            line=dict(width=1, color="rgba(39,174,96,0.3)", dash="dot"),
            annotation_text="Normal Range",
            annotation_position="top left",
            annotation_font_size=10,
            annotation_font_color="rgba(39,174,96,0.7)",
        )

        # Warning bands
        warning_low = ref.get('warning_low')
        warning_high = ref.get('warning_high')
        if warning_low is not None:
            fig.add_hrect(
                y0=warning_low, y1=low,
                fillcolor="rgba(243,156,18,0.06)",
                line_width=0,
            )
        if warning_high is not None:
            fig.add_hrect(
                y0=high, y1=warning_high,
                fillcolor="rgba(243,156,18,0.06)",
                line_width=0,
            )

    # Data points with color coding
    point_colors = []
    for _, row in param_df.iterrows():
        status = row.get('status', 'unknown')
        if status == 'critical':
            point_colors.append('#e94560')
        elif status in ('warning', 'borderline'):
            point_colors.append('#f39c12')
        else:
            point_colors.append('#27ae60')

    # Main data line
    fig.add_trace(go.Scatter(
        x=param_df['date'],
        y=param_df['value'],
        mode='lines+markers',
        name=display_name,
        line=dict(width=2.5, color='#4ecdc4'),
        marker=dict(
            size=10,
            color=point_colors,
            line=dict(width=2, color='white'),
            symbol='circle',
        ),
        hovertemplate=(
            f"<b>{display_name}</b><br>"
            "Date: %{x|%d %b %Y}<br>"
            f"Value: %{{y:.2f}} {unit}<br>"
            "<extra></extra>"
        ),
    ))

    # Trend line (linear regression)
    if show_trend and len(param_df) >= 3:
        x_numeric = np.arange(len(param_df))
        y_values = param_df['value'].values
        try:
            slope, intercept = np.polyfit(x_numeric, y_values, 1)
            trend_y = slope * x_numeric + intercept
            fig.add_trace(go.Scatter(
                x=param_df['date'],
                y=trend_y,
                mode='lines',
                name='Trend',
                line=dict(width=1.5, dash='dash', color='rgba(255,255,255,0.3)'),
                hoverinfo='skip',
            ))
        except Exception:
            pass

    fig.update_layout(
        title=dict(
            text=f"<b>{display_name}</b>",
            font=dict(size=16, color='white'),
            x=0.02,
        ),
        xaxis=dict(
            title="Date",
            gridcolor='rgba(255,255,255,0.05)',
            showgrid=True,
        ),
        yaxis=dict(
            title=f"{display_name} ({unit})",
            gridcolor='rgba(255,255,255,0.05)',
            showgrid=True,
        ),
        height=height,
        hovermode='x unified',
        plot_bgcolor='rgba(26,26,46,0.8)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#a0aec0'),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
        ),
        margin=dict(l=60, r=20, t=60, b=50),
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
    display_df['date'] = display_df['date'].dt.strftime('%Y-%m-%d')

    # Color code status
    def style_status(val):
        colors_map = {
            'normal': 'background-color: rgba(39,174,96,0.2); color: #27ae60',
            'borderline': 'background-color: rgba(243,156,18,0.2); color: #f39c12',
            'warning': 'background-color: rgba(230,126,34,0.2); color: #e67e22',
            'critical': 'background-color: rgba(233,69,96,0.2); color: #e94560',
            'unknown': 'background-color: rgba(128,128,128,0.1); color: #888',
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
