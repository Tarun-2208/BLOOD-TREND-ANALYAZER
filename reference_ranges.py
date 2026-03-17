"""
WHO/ICMR Reference Ranges Database
~40 common blood parameters with normal, warning, and critical bands.
Age/gender-adjusted where applicable.
"""

# Structure: parameter_canonical_name -> {
#   'unit': default unit,
#   'normal': (low, high),
#   'warning_low': value, 'warning_high': value,
#   'critical_low': value, 'critical_high': value,
#   'description': string
# }

REFERENCE_RANGES = {
    # ── Complete Blood Count (CBC) ──────────────────────────────────
    "hemoglobin": {
        "unit": "g/dL",
        "normal": (12.0, 17.5),
        "warning_low": 10.0, "warning_high": 18.5,
        "critical_low": 7.0, "critical_high": 20.0,
        "description": "Hemoglobin",
        "male_normal": (13.0, 17.5),
        "female_normal": (12.0, 15.5),
    },
    "rbc_count": {
        "unit": "million/µL",
        "normal": (4.0, 5.9),
        "warning_low": 3.5, "warning_high": 6.5,
        "critical_low": 2.5, "critical_high": 7.5,
        "description": "Red Blood Cell Count",
    },
    "wbc_count": {
        "unit": "×10³/µL",
        "normal": (4.0, 11.0),
        "warning_low": 3.0, "warning_high": 15.0,
        "critical_low": 2.0, "critical_high": 30.0,
        "description": "White Blood Cell Count",
    },
    "platelet_count": {
        "unit": "×10³/µL",
        "normal": (150.0, 400.0),
        "warning_low": 100.0, "warning_high": 450.0,
        "critical_low": 50.0, "critical_high": 1000.0,
        "description": "Platelet Count",
    },
    "hematocrit": {
        "unit": "%",
        "normal": (36.0, 54.0),
        "warning_low": 30.0, "warning_high": 60.0,
        "critical_low": 20.0, "critical_high": 65.0,
        "description": "Hematocrit (PCV)",
        "male_normal": (38.3, 54.0),
        "female_normal": (36.0, 44.0),
    },
    "mcv": {
        "unit": "fL",
        "normal": (80.0, 100.0),
        "warning_low": 70.0, "warning_high": 110.0,
        "critical_low": 60.0, "critical_high": 120.0,
        "description": "Mean Corpuscular Volume",
    },
    "mch": {
        "unit": "pg",
        "normal": (27.0, 33.0),
        "warning_low": 24.0, "warning_high": 36.0,
        "critical_low": 20.0, "critical_high": 40.0,
        "description": "Mean Corpuscular Hemoglobin",
    },
    "mchc": {
        "unit": "g/dL",
        "normal": (32.0, 36.0),
        "warning_low": 30.0, "warning_high": 38.0,
        "critical_low": 28.0, "critical_high": 40.0,
        "description": "Mean Corpuscular Hemoglobin Concentration",
    },
    "rdw": {
        "unit": "%",
        "normal": (11.5, 14.5),
        "warning_low": 10.0, "warning_high": 16.0,
        "critical_low": 8.0, "critical_high": 20.0,
        "description": "Red Cell Distribution Width",
    },
    "neutrophils": {
        "unit": "%",
        "normal": (40.0, 70.0),
        "warning_low": 30.0, "warning_high": 80.0,
        "critical_low": 20.0, "critical_high": 90.0,
        "description": "Neutrophils",
    },
    "lymphocytes": {
        "unit": "%",
        "normal": (20.0, 40.0),
        "warning_low": 10.0, "warning_high": 50.0,
        "critical_low": 5.0, "critical_high": 60.0,
        "description": "Lymphocytes",
    },
    "monocytes": {
        "unit": "%",
        "normal": (2.0, 8.0),
        "warning_low": 1.0, "warning_high": 12.0,
        "critical_low": 0.0, "critical_high": 20.0,
        "description": "Monocytes",
    },
    "eosinophils": {
        "unit": "%",
        "normal": (1.0, 4.0),
        "warning_low": 0.0, "warning_high": 8.0,
        "critical_low": 0.0, "critical_high": 15.0,
        "description": "Eosinophils",
    },
    "basophils": {
        "unit": "%",
        "normal": (0.0, 1.0),
        "warning_low": 0.0, "warning_high": 2.0,
        "critical_low": 0.0, "critical_high": 5.0,
        "description": "Basophils",
    },
    "esr": {
        "unit": "mm/hr",
        "normal": (0.0, 20.0),
        "warning_low": 0.0, "warning_high": 40.0,
        "critical_low": 0.0, "critical_high": 100.0,
        "description": "Erythrocyte Sedimentation Rate",
    },

    # ── Thyroid Panel ───────────────────────────────────────────────
    "tsh": {
        "unit": "µIU/mL",
        "normal": (0.4, 4.0),
        "warning_low": 0.1, "warning_high": 8.0,
        "critical_low": 0.01, "critical_high": 50.0,
        "description": "Thyroid Stimulating Hormone",
    },
    "t3": {
        "unit": "ng/dL",
        "normal": (80.0, 200.0),
        "warning_low": 60.0, "warning_high": 250.0,
        "critical_low": 40.0, "critical_high": 400.0,
        "description": "Triiodothyronine (T3)",
    },
    "t4": {
        "unit": "µg/dL",
        "normal": (5.0, 12.0),
        "warning_low": 3.0, "warning_high": 15.0,
        "critical_low": 1.0, "critical_high": 25.0,
        "description": "Thyroxine (T4)",
    },
    "free_t3": {
        "unit": "pg/mL",
        "normal": (2.0, 4.4),
        "warning_low": 1.5, "warning_high": 5.5,
        "critical_low": 1.0, "critical_high": 8.0,
        "description": "Free T3",
    },
    "free_t4": {
        "unit": "ng/dL",
        "normal": (0.8, 1.8),
        "warning_low": 0.5, "warning_high": 2.5,
        "critical_low": 0.3, "critical_high": 5.0,
        "description": "Free T4",
    },

    # ── Lipid Profile ──────────────────────────────────────────────
    "total_cholesterol": {
        "unit": "mg/dL",
        "normal": (0.0, 200.0),
        "warning_low": 0.0, "warning_high": 240.0,
        "critical_low": 0.0, "critical_high": 300.0,
        "description": "Total Cholesterol",
    },
    "ldl_cholesterol": {
        "unit": "mg/dL",
        "normal": (0.0, 100.0),
        "warning_low": 0.0, "warning_high": 160.0,
        "critical_low": 0.0, "critical_high": 190.0,
        "description": "LDL Cholesterol",
    },
    "hdl_cholesterol": {
        "unit": "mg/dL",
        "normal": (40.0, 90.0),
        "warning_low": 30.0, "warning_high": 100.0,
        "critical_low": 20.0, "critical_high": 120.0,
        "description": "HDL Cholesterol",
    },
    "triglycerides": {
        "unit": "mg/dL",
        "normal": (0.0, 150.0),
        "warning_low": 0.0, "warning_high": 200.0,
        "critical_low": 0.0, "critical_high": 500.0,
        "description": "Triglycerides",
    },
    "vldl_cholesterol": {
        "unit": "mg/dL",
        "normal": (5.0, 40.0),
        "warning_low": 2.0, "warning_high": 50.0,
        "critical_low": 0.0, "critical_high": 80.0,
        "description": "VLDL Cholesterol",
    },
    "cholesterol_hdl_ratio": {
        "unit": "ratio",
        "normal": (0.0, 5.0),
        "warning_low": 0.0, "warning_high": 6.0,
        "critical_low": 0.0, "critical_high": 8.0,
        "description": "Total Cholesterol / HDL Ratio",
    },

    # ── Liver Function Tests (LFT) ─────────────────────────────────
    "sgot_ast": {
        "unit": "U/L",
        "normal": (5.0, 40.0),
        "warning_low": 0.0, "warning_high": 80.0,
        "critical_low": 0.0, "critical_high": 200.0,
        "description": "SGOT / AST",
    },
    "sgpt_alt": {
        "unit": "U/L",
        "normal": (7.0, 56.0),
        "warning_low": 0.0, "warning_high": 100.0,
        "critical_low": 0.0, "critical_high": 300.0,
        "description": "SGPT / ALT",
    },
    "alkaline_phosphatase": {
        "unit": "U/L",
        "normal": (44.0, 147.0),
        "warning_low": 30.0, "warning_high": 200.0,
        "critical_low": 20.0, "critical_high": 500.0,
        "description": "Alkaline Phosphatase (ALP)",
    },
    "total_bilirubin": {
        "unit": "mg/dL",
        "normal": (0.1, 1.2),
        "warning_low": 0.0, "warning_high": 2.5,
        "critical_low": 0.0, "critical_high": 12.0,
        "description": "Total Bilirubin",
    },
    "direct_bilirubin": {
        "unit": "mg/dL",
        "normal": (0.0, 0.3),
        "warning_low": 0.0, "warning_high": 0.8,
        "critical_low": 0.0, "critical_high": 5.0,
        "description": "Direct Bilirubin",
    },
    "total_protein": {
        "unit": "g/dL",
        "normal": (6.0, 8.3),
        "warning_low": 5.0, "warning_high": 9.0,
        "critical_low": 4.0, "critical_high": 10.0,
        "description": "Total Protein",
    },
    "albumin": {
        "unit": "g/dL",
        "normal": (3.5, 5.5),
        "warning_low": 2.5, "warning_high": 6.0,
        "critical_low": 1.5, "critical_high": 7.0,
        "description": "Albumin",
    },
    "globulin": {
        "unit": "g/dL",
        "normal": (2.0, 3.5),
        "warning_low": 1.5, "warning_high": 4.5,
        "critical_low": 1.0, "critical_high": 6.0,
        "description": "Globulin",
    },
    "ag_ratio": {
        "unit": "ratio",
        "normal": (1.0, 2.5),
        "warning_low": 0.7, "warning_high": 3.0,
        "critical_low": 0.4, "critical_high": 4.0,
        "description": "Albumin/Globulin Ratio",
    },
    "ggt": {
        "unit": "U/L",
        "normal": (9.0, 48.0),
        "warning_low": 0.0, "warning_high": 80.0,
        "critical_low": 0.0, "critical_high": 200.0,
        "description": "Gamma-Glutamyl Transferase",
    },

    # ── Diabetes / Blood Sugar ──────────────────────────────────────
    "fasting_glucose": {
        "unit": "mg/dL",
        "normal": (70.0, 100.0),
        "warning_low": 55.0, "warning_high": 125.0,
        "critical_low": 40.0, "critical_high": 400.0,
        "description": "Fasting Blood Glucose",
    },
    "pp_glucose": {
        "unit": "mg/dL",
        "normal": (70.0, 140.0),
        "warning_low": 55.0, "warning_high": 200.0,
        "critical_low": 40.0, "critical_high": 400.0,
        "description": "Post-Prandial Blood Glucose",
    },
    "hba1c": {
        "unit": "%",
        "normal": (4.0, 5.6),
        "warning_low": 3.0, "warning_high": 6.4,
        "critical_low": 2.0, "critical_high": 14.0,
        "description": "Glycated Hemoglobin (HbA1c)",
    },
    "random_glucose": {
        "unit": "mg/dL",
        "normal": (70.0, 140.0),
        "warning_low": 55.0, "warning_high": 200.0,
        "critical_low": 40.0, "critical_high": 500.0,
        "description": "Random Blood Glucose",
    },

    # ── Kidney / Renal ──────────────────────────────────────────────
    "blood_urea": {
        "unit": "mg/dL",
        "normal": (7.0, 20.0),
        "warning_low": 3.0, "warning_high": 40.0,
        "critical_low": 2.0, "critical_high": 100.0,
        "description": "Blood Urea",
    },
    "serum_creatinine": {
        "unit": "mg/dL",
        "normal": (0.6, 1.2),
        "warning_low": 0.3, "warning_high": 2.0,
        "critical_low": 0.2, "critical_high": 10.0,
        "description": "Serum Creatinine",
    },
    "uric_acid": {
        "unit": "mg/dL",
        "normal": (3.4, 7.0),
        "warning_low": 2.0, "warning_high": 9.0,
        "critical_low": 1.0, "critical_high": 12.0,
        "description": "Uric Acid",
    },
    "bun": {
        "unit": "mg/dL",
        "normal": (6.0, 24.0),
        "warning_low": 3.0, "warning_high": 40.0,
        "critical_low": 2.0, "critical_high": 100.0,
        "description": "Blood Urea Nitrogen",
    },

    # ── Iron Studies ────────────────────────────────────────────────
    "serum_iron": {
        "unit": "µg/dL",
        "normal": (60.0, 170.0),
        "warning_low": 40.0, "warning_high": 200.0,
        "critical_low": 20.0, "critical_high": 300.0,
        "description": "Serum Iron",
    },
    "ferritin": {
        "unit": "ng/mL",
        "normal": (20.0, 250.0),
        "warning_low": 10.0, "warning_high": 400.0,
        "critical_low": 5.0, "critical_high": 1000.0,
        "description": "Ferritin",
    },
    "tibc": {
        "unit": "µg/dL",
        "normal": (250.0, 400.0),
        "warning_low": 200.0, "warning_high": 500.0,
        "critical_low": 100.0, "critical_high": 600.0,
        "description": "Total Iron Binding Capacity",
    },

    # ── Vitamins ────────────────────────────────────────────────────
    "vitamin_d": {
        "unit": "ng/mL",
        "normal": (30.0, 100.0),
        "warning_low": 20.0, "warning_high": 120.0,
        "critical_low": 10.0, "critical_high": 150.0,
        "description": "Vitamin D (25-OH)",
    },
    "vitamin_b12": {
        "unit": "pg/mL",
        "normal": (200.0, 900.0),
        "warning_low": 150.0, "warning_high": 1000.0,
        "critical_low": 100.0, "critical_high": 2000.0,
        "description": "Vitamin B12",
    },
    "folate": {
        "unit": "ng/mL",
        "normal": (3.0, 20.0),
        "warning_low": 2.0, "warning_high": 25.0,
        "critical_low": 1.0, "critical_high": 30.0,
        "description": "Folate (Folic Acid)",
    },
}

# Unit conversion factors: (from_unit, to_unit) -> multiplier
UNIT_CONVERSIONS = {
    # Glucose
    ("mg/dL", "mmol/L", "glucose"): 0.0555,
    ("mmol/L", "mg/dL", "glucose"): 18.018,
    # Cholesterol
    ("mg/dL", "mmol/L", "cholesterol"): 0.02586,
    ("mmol/L", "mg/dL", "cholesterol"): 38.67,
    # Triglycerides
    ("mg/dL", "mmol/L", "triglycerides"): 0.01129,
    ("mmol/L", "mg/dL", "triglycerides"): 88.57,
    # Creatinine
    ("mg/dL", "µmol/L", "creatinine"): 88.4,
    ("µmol/L", "mg/dL", "creatinine"): 0.0113,
    # Uric acid
    ("mg/dL", "µmol/L", "uric_acid"): 59.48,
    ("µmol/L", "mg/dL", "uric_acid"): 0.0168,
    # Bilirubin
    ("mg/dL", "µmol/L", "bilirubin"): 17.1,
    ("µmol/L", "mg/dL", "bilirubin"): 0.0585,
    # Iron
    ("µg/dL", "µmol/L", "iron"): 0.179,
    ("µmol/L", "µg/dL", "iron"): 5.587,
    # TSH
    ("µIU/mL", "mIU/L", "tsh"): 1.0,
    ("mIU/L", "µIU/mL", "tsh"): 1.0,
    # Hemoglobin
    ("g/dL", "g/L", "hemoglobin"): 10.0,
    ("g/L", "g/dL", "hemoglobin"): 0.1,
}

# Clinically significant change thresholds (delta that warrants attention)
SIGNIFICANT_CHANGES = {
    "hemoglobin": 0.3,        # g/dL drop
    "hba1c": 0.3,             # % change
    "fasting_glucose": 15.0,  # mg/dL
    "total_cholesterol": 20.0,
    "ldl_cholesterol": 15.0,
    "tsh": 1.0,
    "serum_creatinine": 0.3,
    "sgpt_alt": 20.0,
    "sgot_ast": 20.0,
    "platelet_count": 30.0,
    "wbc_count": 2.0,
}


def get_reference_range(parameter_name):
    """Get reference range for a parameter."""
    return REFERENCE_RANGES.get(parameter_name, None)


def get_conversion_factor(from_unit, to_unit, category):
    """Get unit conversion factor."""
    key = (from_unit, to_unit, category)
    return UNIT_CONVERSIONS.get(key, None)
