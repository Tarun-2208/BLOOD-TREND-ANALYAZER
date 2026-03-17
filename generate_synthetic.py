"""
Synthetic Blood Report PDF Generator
Generates 50+ realistic blood reports with varied layouts, plus ground-truth annotations.
Simulates patient timelines with 5-10 reports over 6-18 months.
"""

import json
import random
import os
from datetime import datetime, timedelta
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm, cm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

from reference_ranges import REFERENCE_RANGES


# ── Lab names and doctor names for realistic reports ────────────────
LAB_NAMES = [
    "HealthCare Diagnostics Pvt Ltd",
    "City Path Labs & Diagnostics",
    "MedTech Reference Laboratory",
    "Apollo Diagnostic Centre",
    "SRL Diagnostics",
    "Dr. Lal PathLabs",
    "Thyrocare Technologies",
    "Metropolis Healthcare Lab",
    "Suburban Diagnostics",
    "Core Diagnostics",
]

DOCTOR_NAMES = [
    "Dr. Rajesh Kumar", "Dr. Priya Sharma", "Dr. Anil Gupta",
    "Dr. Sunita Patel", "Dr. Vikram Singh", "Dr. Meena Rao",
    "Dr. Suresh Reddy", "Dr. Anita Desai", "Dr. Ramesh Nair",
    "Dr. Kavita Joshi",
]

PATIENT_NAMES = [
    "Rajesh Kumar", "Priya Sharma", "Amit Patel", "Sunita Gupta",
    "Vikram Singh", "Meena Rao", "Rahul Verma", "Anjali Desai",
]

# Parameter display name variations for each report type
REPORT_TYPE_PARAMS = {
    "cbc": {
        "title": "Complete Blood Count (CBC)",
        "params": [
            ("hemoglobin", ["Hemoglobin", "Hb", "HGB", "Haemoglobin"]),
            ("rbc_count", ["RBC Count", "RBC", "Red Blood Cells"]),
            ("wbc_count", ["WBC Count", "WBC", "Total Leucocyte Count", "TLC"]),
            ("platelet_count", ["Platelet Count", "Platelets", "PLT"]),
            ("hematocrit", ["Hematocrit", "HCT", "PCV"]),
            ("mcv", ["MCV", "Mean Corpuscular Volume"]),
            ("mch", ["MCH", "Mean Corpuscular Hemoglobin"]),
            ("mchc", ["MCHC"]),
            ("rdw", ["RDW", "RDW-CV"]),
            ("neutrophils", ["Neutrophils", "Neutrophil %"]),
            ("lymphocytes", ["Lymphocytes", "Lymphocyte %"]),
            ("monocytes", ["Monocytes"]),
            ("eosinophils", ["Eosinophils"]),
            ("basophils", ["Basophils"]),
            ("esr", ["ESR", "Erythrocyte Sedimentation Rate"]),
        ],
    },
    "thyroid": {
        "title": "Thyroid Profile",
        "params": [
            ("tsh", ["TSH", "Thyroid Stimulating Hormone", "TSH (Ultrasensitive)"]),
            ("t3", ["T3", "Triiodothyronine", "Total T3"]),
            ("t4", ["T4", "Thyroxine", "Total T4"]),
            ("free_t3", ["Free T3", "FT3"]),
            ("free_t4", ["Free T4", "FT4"]),
        ],
    },
    "lipid": {
        "title": "Lipid Profile",
        "params": [
            ("total_cholesterol", ["Total Cholesterol", "Cholesterol"]),
            ("ldl_cholesterol", ["LDL Cholesterol", "LDL", "LDL-C"]),
            ("hdl_cholesterol", ["HDL Cholesterol", "HDL", "HDL-C"]),
            ("triglycerides", ["Triglycerides", "TG"]),
            ("vldl_cholesterol", ["VLDL Cholesterol", "VLDL"]),
            ("cholesterol_hdl_ratio", ["Total Cholesterol/HDL Ratio", "TC/HDL Ratio"]),
        ],
    },
    "liver": {
        "title": "Liver Function Test (LFT)",
        "params": [
            ("sgot_ast", ["SGOT (AST)", "AST", "SGOT"]),
            ("sgpt_alt", ["SGPT (ALT)", "ALT", "SGPT"]),
            ("alkaline_phosphatase", ["Alkaline Phosphatase", "ALP"]),
            ("total_bilirubin", ["Total Bilirubin", "Bilirubin Total"]),
            ("direct_bilirubin", ["Direct Bilirubin"]),
            ("total_protein", ["Total Protein"]),
            ("albumin", ["Albumin"]),
            ("globulin", ["Globulin"]),
            ("ag_ratio", ["A/G Ratio", "Albumin/Globulin Ratio"]),
            ("ggt", ["GGT", "Gamma GT"]),
        ],
    },
    "diabetes": {
        "title": "Diabetes / Blood Sugar Panel",
        "params": [
            ("fasting_glucose", ["Fasting Blood Sugar", "FBS", "Fasting Glucose"]),
            ("pp_glucose", ["Post Prandial Blood Sugar", "PPBS", "PP Glucose"]),
            ("hba1c", ["HbA1c", "Glycated Hemoglobin", "HbA1C"]),
        ],
    },
}


def generate_param_value(canonical_name, trend_offset=0):
    """Generate a realistic value for a parameter, optionally with trend offset."""
    ref = REFERENCE_RANGES.get(canonical_name)
    if not ref:
        return round(random.uniform(1, 100), 1)

    normal_low, normal_high = ref['normal']
    mid = (normal_low + normal_high) / 2
    spread = (normal_high - normal_low)

    # 70% normal, 20% borderline, 10% abnormal
    r = random.random()
    if r < 0.70:
        value = random.gauss(mid + trend_offset, spread * 0.15)
    elif r < 0.90:
        # Borderline
        if random.random() < 0.5:
            value = random.uniform(normal_low - spread * 0.2, normal_low)
        else:
            value = random.uniform(normal_high, normal_high + spread * 0.2)
        value += trend_offset
    else:
        # Abnormal
        if random.random() < 0.5:
            value = random.uniform(ref.get('critical_low', normal_low * 0.5),
                                   normal_low - spread * 0.1)
        else:
            value = random.uniform(normal_high + spread * 0.1,
                                   ref.get('critical_high', normal_high * 2))
        value += trend_offset

    # Clamp to reasonable bounds
    crit_low = ref.get('critical_low', 0)
    crit_high = ref.get('critical_high', normal_high * 3)
    value = max(crit_low * 0.5, min(crit_high * 1.2, value))

    # Round appropriately
    if value > 100:
        return round(value, 0)
    elif value > 10:
        return round(value, 1)
    else:
        return round(value, 2)


def create_pdf_report(output_path, report_data, layout_style="table"):
    """Create a PDF blood report with given data."""
    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        rightMargin=15 * mm,
        leftMargin=15 * mm,
        topMargin=15 * mm,
        bottomMargin=15 * mm,
    )

    styles = getSampleStyleSheet()
    elements = []

    # ── Header ──
    header_style = ParagraphStyle(
        'Header', parent=styles['Title'],
        fontSize=14, textColor=colors.darkblue, spaceAfter=2 * mm
    )
    elements.append(Paragraph(report_data['lab_name'], header_style))

    subheader_style = ParagraphStyle(
        'SubHeader', parent=styles['Normal'],
        fontSize=9, textColor=colors.grey, alignment=TA_CENTER
    )
    elements.append(Paragraph("NABL Accredited | ISO 15189:2012 Certified", subheader_style))
    elements.append(Spacer(1, 3 * mm))
    elements.append(HRFlowable(width="100%", thickness=1, color=colors.darkblue))
    elements.append(Spacer(1, 3 * mm))

    # ── Patient Info ──
    info_style = ParagraphStyle('Info', parent=styles['Normal'], fontSize=9)
    patient_info = f"""
    <b>Patient Name:</b> {report_data['patient_name']} &nbsp;&nbsp;&nbsp;
    <b>Age/Gender:</b> {report_data['age']}/{report_data['gender']} &nbsp;&nbsp;&nbsp;
    <b>Date:</b> {report_data['date'].strftime('%d/%m/%Y')} &nbsp;&nbsp;&nbsp;
    <b>Ref. By:</b> {report_data['doctor']}
    """
    elements.append(Paragraph(patient_info, info_style))
    elements.append(Spacer(1, 3 * mm))
    elements.append(HRFlowable(width="100%", thickness=0.5, color=colors.grey))
    elements.append(Spacer(1, 3 * mm))

    # ── Test Title ──
    title_style = ParagraphStyle(
        'TestTitle', parent=styles['Heading2'],
        fontSize=12, textColor=colors.darkblue
    )
    elements.append(Paragraph(report_data['test_title'], title_style))
    elements.append(Spacer(1, 3 * mm))

    # ── Results Table ──
    if layout_style == "table":
        table_data = [["Test Name", "Result", "Unit", "Reference Range"]]

        for param in report_data['parameters']:
            ref_str = param.get('ref_range', '')
            table_data.append([
                param['display_name'],
                str(param['value']),
                param['unit'],
                ref_str,
            ])

        t = Table(table_data, colWidths=[55 * mm, 30 * mm, 30 * mm, 45 * mm])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.Color(0.1, 0.2, 0.5)),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('TOPPADDING', (0, 0), (-1, 0), 8),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('ALIGN', (1, 1), (1, -1), 'CENTER'),
            ('ALIGN', (2, 1), (2, -1), 'CENTER'),
            ('ALIGN', (3, 1), (3, -1), 'CENTER'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.Color(0.95, 0.95, 1.0), colors.white]),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING', (0, 1), (-1, -1), 5),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 5),
        ]))
        elements.append(t)

    elif layout_style == "kv":
        # Key-Value style layout
        for param in report_data['parameters']:
            ref_str = f"  (Ref: {param.get('ref_range', '')})" if param.get('ref_range') else ""
            line = f"<b>{param['display_name']}</b>: {param['value']} {param['unit']}{ref_str}"
            elements.append(Paragraph(line, ParagraphStyle(
                'KVLine', parent=styles['Normal'], fontSize=9, spaceAfter=2 * mm
            )))

    elif layout_style == "mixed":
        # Mixed: some in table, some as KV
        mid = len(report_data['parameters']) // 2

        # First half as table
        table_params = report_data['parameters'][:mid]
        table_data = [["Investigation", "Value", "Unit", "Normal Range"]]
        for param in table_params:
            table_data.append([
                param['display_name'], str(param['value']),
                param['unit'], param.get('ref_range', '')
            ])

        t = Table(table_data, colWidths=[55 * mm, 30 * mm, 30 * mm, 45 * mm])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.Color(0.2, 0.4, 0.3)),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.Color(0.92, 0.98, 0.92), colors.white]),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ]))
        elements.append(t)
        elements.append(Spacer(1, 5 * mm))

        # Second half as KV
        for param in report_data['parameters'][mid:]:
            ref_str = f"  [{param.get('ref_range', '')}]" if param.get('ref_range') else ""
            line = f"{param['display_name']} - {param['value']} {param['unit']}{ref_str}"
            elements.append(Paragraph(line, ParagraphStyle(
                'KVLine2', parent=styles['Normal'], fontSize=9, spaceAfter=2 * mm
            )))

    # ── Footer ──
    elements.append(Spacer(1, 8 * mm))
    elements.append(HRFlowable(width="100%", thickness=0.5, color=colors.grey))
    elements.append(Spacer(1, 3 * mm))

    footer_style = ParagraphStyle('Footer', parent=styles['Normal'],
                                  fontSize=7, textColor=colors.grey)
    elements.append(Paragraph(
        "This is a computer generated report. Results should be correlated clinically. "
        "*** End of Report ***",
        footer_style
    ))

    doc.build(elements)


def generate_patient_timeline(patient_name, n_reports, start_date, report_types=None):
    """Generate a timeline of reports for one patient with realistic trends."""
    if report_types is None:
        report_types = random.sample(list(REPORT_TYPE_PARAMS.keys()),
                                     k=min(3, len(REPORT_TYPE_PARAMS)))

    reports = []
    current_date = start_date

    # Pick 1-3 parameters to have a trend
    trending_params = {}
    for rt in report_types:
        params = REPORT_TYPE_PARAMS[rt]["params"]
        if random.random() < 0.6:  # 60% chance of having a trending parameter
            tp = random.choice(params)
            direction = random.choice([-1, 1])
            magnitude = random.uniform(0.01, 0.05)  # relative per report
            trending_params[tp[0]] = (direction, magnitude)

    for i in range(n_reports):
        # Random gap between reports (2-8 weeks)
        if i > 0:
            gap_days = random.randint(14, 60)
            current_date += timedelta(days=gap_days)

        for report_type in report_types:
            rt_def = REPORT_TYPE_PARAMS[report_type]
            parameters = []

            for canonical, name_variants in rt_def["params"]:
                display_name = random.choice(name_variants)
                ref = REFERENCE_RANGES.get(canonical, {})
                unit = ref.get("unit", "")

                # Calculate trend offset
                trend_offset = 0
                if canonical in trending_params:
                    direction, magnitude = trending_params[canonical]
                    normal_range = ref.get("normal", (0, 100))
                    spread = normal_range[1] - normal_range[0]
                    trend_offset = direction * magnitude * spread * i

                value = generate_param_value(canonical, trend_offset)
                normal = ref.get("normal", (0, 999))
                ref_range_str = f"{normal[0]} - {normal[1]}"

                parameters.append({
                    "canonical_name": canonical,
                    "display_name": display_name,
                    "value": value,
                    "unit": unit,
                    "ref_range": ref_range_str,
                })

            report = {
                "patient_name": patient_name,
                "age": random.randint(25, 65),
                "gender": random.choice(["M", "F"]),
                "date": current_date,
                "lab_name": random.choice(LAB_NAMES),
                "doctor": random.choice(DOCTOR_NAMES),
                "test_title": rt_def["title"],
                "report_type": report_type,
                "parameters": parameters,
            }
            reports.append(report)

    return reports


def generate_all_synthetic_data(output_dir="synthetic_reports",
                                 gt_dir="ground_truth",
                                 n_patients=6,
                                 reports_per_patient=8):
    """Generate a full synthetic dataset with ground truth."""
    output_path = Path(output_dir)
    gt_path = Path(gt_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    gt_path.mkdir(parents=True, exist_ok=True)

    all_ground_truth = {}
    report_count = 0

    print(f"Generating reports for {n_patients} patients...")

    for patient_idx in range(n_patients):
        patient_name = PATIENT_NAMES[patient_idx % len(PATIENT_NAMES)]
        start_date = datetime(2024, 1, 1) + timedelta(days=random.randint(0, 90))
        n_reports = random.randint(max(5, reports_per_patient - 2),
                                   reports_per_patient + 2)

        # Each patient gets 1-3 report types
        n_types = random.randint(1, 3)
        report_types = random.sample(list(REPORT_TYPE_PARAMS.keys()), k=n_types)

        reports = generate_patient_timeline(
            patient_name, n_reports, start_date, report_types
        )

        for report in reports:
            report_count += 1
            layout = random.choice(["table", "table", "table", "kv", "mixed"])
            filename = (
                f"patient{patient_idx + 1}_{report['report_type']}_"
                f"{report['date'].strftime('%Y%m%d')}_{report_count:03d}.pdf"
            )
            pdf_path = output_path / filename

            create_pdf_report(pdf_path, report, layout_style=layout)

            # Ground truth
            gt_entry = {
                "file": filename,
                "patient_name": report["patient_name"],
                "date": report["date"].strftime("%Y-%m-%d"),
                "lab_name": report["lab_name"],
                "report_type": report["report_type"],
                "layout": layout,
                "parameters": [
                    {
                        "canonical_name": p["canonical_name"],
                        "display_name": p["display_name"],
                        "value": p["value"],
                        "unit": p["unit"],
                        "ref_range": p["ref_range"],
                    }
                    for p in report["parameters"]
                ],
            }
            all_ground_truth[filename] = gt_entry

            print(f"  [{report_count:3d}] {filename} ({layout} layout)")

    # Save ground truth
    gt_file = gt_path / "ground_truth.json"
    with open(gt_file, 'w') as f:
        json.dump(all_ground_truth, f, indent=2, default=str)

    print(f"\nGenerated {report_count} reports in '{output_path}/'")
    print(f"Ground truth saved to '{gt_file}'")

    return report_count


if __name__ == "__main__":
    print("=" * 60)
    print("Synthetic Blood Report Generator")
    print("=" * 60)

    count = generate_all_synthetic_data(
        n_patients=6,
        reports_per_patient=8,
    )

    print(f"\nDone! {count} synthetic PDFs generated.")
