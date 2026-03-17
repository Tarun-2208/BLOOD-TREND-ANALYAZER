"""
Parameter Normalizer
Maps varied parameter names to canonical names and handles unit conversions.
200+ aliases covering common blood report naming variations.
"""

import difflib
from reference_ranges import REFERENCE_RANGES, UNIT_CONVERSIONS


# ── Canonical Name Aliases ──────────────────────────────────────────
# Maps aliases (lowercase) → canonical parameter name
PARAMETER_ALIASES = {
    # Hemoglobin
    "hemoglobin": "hemoglobin", "hb": "hemoglobin", "hgb": "hemoglobin",
    "haemoglobin": "hemoglobin", "hb%": "hemoglobin", "hemoglobin (hb)": "hemoglobin",
    "haemoglobin (hb)": "hemoglobin",

    # RBC
    "rbc count": "rbc_count", "rbc": "rbc_count", "red blood cell count": "rbc_count",
    "red blood cells": "rbc_count", "erythrocyte count": "rbc_count",
    "total rbc count": "rbc_count", "rbc (red blood cells)": "rbc_count",

    # WBC
    "wbc count": "wbc_count", "wbc": "wbc_count", "white blood cell count": "wbc_count",
    "white blood cells": "wbc_count", "leucocyte count": "wbc_count",
    "total wbc count": "wbc_count", "total leucocyte count": "wbc_count",
    "tlc": "wbc_count", "wbc (white blood cells)": "wbc_count",

    # Platelets
    "platelet count": "platelet_count", "platelets": "platelet_count",
    "plt": "platelet_count", "thrombocyte count": "platelet_count",
    "platelet (plt)": "platelet_count",

    # Hematocrit / PCV
    "hematocrit": "hematocrit", "hct": "hematocrit", "pcv": "hematocrit",
    "packed cell volume": "hematocrit", "haematocrit": "hematocrit",

    # MCV, MCH, MCHC
    "mcv": "mcv", "mean corpuscular volume": "mcv",
    "mch": "mch", "mean corpuscular hemoglobin": "mch",
    "mean corpuscular haemoglobin": "mch",
    "mchc": "mchc", "mean corpuscular hemoglobin concentration": "mchc",
    "mean corpuscular haemoglobin concentration": "mchc",

    # RDW
    "rdw": "rdw", "rdw-cv": "rdw", "red cell distribution width": "rdw",
    "rdw cv": "rdw",

    # Differentials
    "neutrophils": "neutrophils", "neutrophil": "neutrophils",
    "neutrophils %": "neutrophils", "segmented neutrophils": "neutrophils",
    "polymorphs": "neutrophils",
    "lymphocytes": "lymphocytes", "lymphocyte": "lymphocytes",
    "lymphocytes %": "lymphocytes", "lymphs": "lymphocytes",
    "monocytes": "monocytes", "monocyte": "monocytes", "monocytes %": "monocytes",
    "eosinophils": "eosinophils", "eosinophil": "eosinophils",
    "eosinophils %": "eosinophils",
    "basophils": "basophils", "basophil": "basophils", "basophils %": "basophils",

    # ESR
    "esr": "esr", "erythrocyte sedimentation rate": "esr",
    "sed rate": "esr", "sedimentation rate": "esr",

    # Thyroid
    "tsh": "tsh", "thyroid stimulating hormone": "tsh",
    "serum tsh": "tsh", "tsh (ultrasensitive)": "tsh", "tsh ultrasensitive": "tsh",
    "t3": "t3", "triiodothyronine": "t3", "total t3": "t3", "serum t3": "t3",
    "t4": "t4", "thyroxine": "t4", "total t4": "t4", "serum t4": "t4",
    "free t3": "free_t3", "ft3": "free_t3", "free triiodothyronine": "free_t3",
    "free t4": "free_t4", "ft4": "free_t4", "free thyroxine": "free_t4",

    # Lipid Profile
    "total cholesterol": "total_cholesterol", "cholesterol": "total_cholesterol",
    "cholesterol total": "total_cholesterol", "serum cholesterol": "total_cholesterol",
    "tc": "total_cholesterol",
    "ldl cholesterol": "ldl_cholesterol", "ldl": "ldl_cholesterol",
    "ldl-c": "ldl_cholesterol", "ldl direct": "ldl_cholesterol",
    "low density lipoprotein": "ldl_cholesterol",
    "hdl cholesterol": "hdl_cholesterol", "hdl": "hdl_cholesterol",
    "hdl-c": "hdl_cholesterol", "high density lipoprotein": "hdl_cholesterol",
    "triglycerides": "triglycerides", "triglyceride": "triglycerides",
    "tg": "triglycerides", "serum triglycerides": "triglycerides",
    "trigs": "triglycerides",
    "vldl cholesterol": "vldl_cholesterol", "vldl": "vldl_cholesterol",
    "vldl-c": "vldl_cholesterol",
    "cholesterol/hdl ratio": "cholesterol_hdl_ratio",
    "tc/hdl ratio": "cholesterol_hdl_ratio",
    "chol/hdl ratio": "cholesterol_hdl_ratio",

    # Liver
    "sgot": "sgot_ast", "ast": "sgot_ast", "sgot/ast": "sgot_ast",
    "sgot (ast)": "sgot_ast", "aspartate aminotransferase": "sgot_ast",
    "aspartate transaminase": "sgot_ast", "ast/sgot": "sgot_ast",
    "sgpt": "sgpt_alt", "alt": "sgpt_alt", "sgpt/alt": "sgpt_alt",
    "sgpt (alt)": "sgpt_alt", "alanine aminotransferase": "sgpt_alt",
    "alanine transaminase": "sgpt_alt", "alt/sgpt": "sgpt_alt",
    "alkaline phosphatase": "alkaline_phosphatase", "alp": "alkaline_phosphatase",
    "alk phos": "alkaline_phosphatase", "serum alkaline phosphatase": "alkaline_phosphatase",
    "total bilirubin": "total_bilirubin", "bilirubin total": "total_bilirubin",
    "bilirubin (total)": "total_bilirubin", "serum bilirubin": "total_bilirubin",
    "t. bilirubin": "total_bilirubin", "t.bil": "total_bilirubin",
    "direct bilirubin": "direct_bilirubin", "bilirubin direct": "direct_bilirubin",
    "conjugated bilirubin": "direct_bilirubin", "d. bilirubin": "direct_bilirubin",
    "total protein": "total_protein", "serum total protein": "total_protein",
    "tp": "total_protein",
    "albumin": "albumin", "serum albumin": "albumin", "alb": "albumin",
    "globulin": "globulin", "serum globulin": "globulin",
    "a/g ratio": "ag_ratio", "albumin/globulin ratio": "ag_ratio",
    "ag ratio": "ag_ratio", "a:g ratio": "ag_ratio",
    "ggt": "ggt", "gamma gt": "ggt", "gamma-glutamyl transferase": "ggt",
    "gamma glutamyl transferase": "ggt", "ggtp": "ggt",

    # Blood Sugar
    "fasting glucose": "fasting_glucose", "fasting blood sugar": "fasting_glucose",
    "fbs": "fasting_glucose", "fasting blood glucose": "fasting_glucose",
    "glucose fasting": "fasting_glucose", "fasting sugar": "fasting_glucose",
    "glucose (fasting)": "fasting_glucose",
    "pp glucose": "pp_glucose", "post prandial glucose": "pp_glucose",
    "ppbs": "pp_glucose", "post prandial blood sugar": "pp_glucose",
    "pp blood sugar": "pp_glucose", "glucose (pp)": "pp_glucose",
    "2 hr pp glucose": "pp_glucose",
    "hba1c": "hba1c", "glycated hemoglobin": "hba1c",
    "glycated haemoglobin": "hba1c", "glycosylated hemoglobin": "hba1c",
    "hb a1c": "hba1c", "a1c": "hba1c", "hemoglobin a1c": "hba1c",
    "haemoglobin a1c": "hba1c",
    "random glucose": "random_glucose", "random blood sugar": "random_glucose",
    "rbs": "random_glucose", "blood sugar random": "random_glucose",
    "glucose random": "random_glucose",

    # Kidney
    "blood urea": "blood_urea", "urea": "blood_urea", "serum urea": "blood_urea",
    "serum creatinine": "serum_creatinine", "creatinine": "serum_creatinine",
    "s. creatinine": "serum_creatinine", "creat": "serum_creatinine",
    "uric acid": "uric_acid", "serum uric acid": "uric_acid",
    "s. uric acid": "uric_acid",
    "bun": "bun", "blood urea nitrogen": "bun",

    # Iron
    "serum iron": "serum_iron", "iron": "serum_iron", "s. iron": "serum_iron",
    "ferritin": "ferritin", "serum ferritin": "ferritin", "s. ferritin": "ferritin",
    "tibc": "tibc", "total iron binding capacity": "tibc",
    "iron binding capacity": "tibc",

    # Vitamins
    "vitamin d": "vitamin_d", "vit d": "vitamin_d", "25-oh vitamin d": "vitamin_d",
    "25 hydroxy vitamin d": "vitamin_d", "calcidiol": "vitamin_d",
    "vitamin d 25-hydroxy": "vitamin_d", "vit d3": "vitamin_d",
    "vitamin b12": "vitamin_b12", "vit b12": "vitamin_b12",
    "cyanocobalamin": "vitamin_b12", "cobalamin": "vitamin_b12",
    "b12": "vitamin_b12", "serum b12": "vitamin_b12",
    "folate": "folate", "folic acid": "folate", "serum folate": "folate",
}

# Unit aliases → standard unit
UNIT_ALIASES = {
    "g/dl": "g/dL", "g/DL": "g/dL", "gm/dl": "g/dL", "gms/dl": "g/dL",
    "mg/dl": "mg/dL", "mg/DL": "mg/dL",
    "mmol/l": "mmol/L", "MMOL/L": "mmol/L",
    "u/l": "U/L", "u/L": "U/L", "U/l": "U/L", "iu/l": "U/L", "IU/L": "U/L",
    "uiu/ml": "µIU/mL", "uIU/mL": "µIU/mL", "µiu/ml": "µIU/mL",
    "miu/l": "mIU/L", "mIU/l": "mIU/L",
    "ng/dl": "ng/dL", "ng/DL": "ng/dL",
    "ng/ml": "ng/mL", "ng/ML": "ng/mL",
    "pg/ml": "pg/mL", "pg/ML": "pg/mL",
    "ug/dl": "µg/dL", "µg/dl": "µg/dL", "mcg/dl": "µg/dL",
    "umol/l": "µmol/L", "µmol/l": "µmol/L",
    "fl": "fL", "femtoliters": "fL",
    "pg": "pg", "picograms": "pg",
    "%": "%", "percent": "%",
    "mm/hr": "mm/hr", "mm/1st hr": "mm/hr", "mm/1st hour": "mm/hr",
    "million/ul": "million/µL", "mill/ul": "million/µL", "x10^6/ul": "million/µL",
    "million/µl": "million/µL", "mill/cumm": "million/µL", "million cells/ul": "million/µL",
    "x10^3/ul": "×10³/µL", "thousand/ul": "×10³/µL", "x10^3/µl": "×10³/µL",
    "x10³/µl": "×10³/µL", "thou/cumm": "×10³/µL", "cells/cumm": "×10³/µL",
    "lakh/cumm": "×10³/µL",
    "ratio": "ratio",
    "g/l": "g/L", "gm/l": "g/L",
}

# Category mapping for unit conversion lookup
PARAMETER_CATEGORIES = {
    "fasting_glucose": "glucose", "pp_glucose": "glucose", "random_glucose": "glucose",
    "total_cholesterol": "cholesterol", "ldl_cholesterol": "cholesterol",
    "hdl_cholesterol": "cholesterol", "vldl_cholesterol": "cholesterol",
    "triglycerides": "triglycerides",
    "serum_creatinine": "creatinine",
    "uric_acid": "uric_acid",
    "total_bilirubin": "bilirubin", "direct_bilirubin": "bilirubin",
    "serum_iron": "iron",
    "tsh": "tsh",
    "hemoglobin": "hemoglobin",
}


class ParameterNormalizer:
    """Normalizes blood report parameter names and units to canonical forms."""

    def __init__(self):
        self.aliases = PARAMETER_ALIASES
        self.unit_aliases = UNIT_ALIASES
        self.categories = PARAMETER_CATEGORIES

    def normalize_name(self, raw_name):
        """
        Map a raw parameter name to its canonical form.
        Uses exact match first, then fuzzy matching.
        """
        if not raw_name:
            return None

        cleaned = raw_name.strip().lower()
        # Remove extra whitespace
        cleaned = " ".join(cleaned.split())

        # Exact match
        if cleaned in self.aliases:
            return self.aliases[cleaned]

        # Try without parenthetical content
        import re
        no_parens = re.sub(r'\(.*?\)', '', cleaned).strip()
        no_parens = " ".join(no_parens.split())
        if no_parens in self.aliases:
            return self.aliases[no_parens]

        # Fuzzy match (threshold = 0.75)
        all_aliases = list(self.aliases.keys())
        matches = difflib.get_close_matches(cleaned, all_aliases, n=1, cutoff=0.75)
        if matches:
            return self.aliases[matches[0]]

        return None

    def normalize_unit(self, raw_unit):
        """Normalize a unit string to its canonical form."""
        if not raw_unit:
            return None
        cleaned = raw_unit.strip()
        return self.unit_aliases.get(cleaned, self.unit_aliases.get(cleaned.lower(), cleaned))

    def convert_units(self, parameter, value, from_unit, to_unit):
        """
        Convert a parameter value from one unit to another.
        Returns converted value or None if conversion not available.
        """
        from_unit = self.normalize_unit(from_unit)
        to_unit = self.normalize_unit(to_unit)

        if from_unit == to_unit:
            return value

        category = self.categories.get(parameter)
        if not category:
            return None

        key = (from_unit, to_unit, category)
        factor = UNIT_CONVERSIONS.get(key)
        if factor:
            return round(value * factor, 4)
        return None

    def normalize_to_standard_unit(self, parameter, value, unit):
        """
        Convert value to the standard unit defined in REFERENCE_RANGES.
        Returns (converted_value, standard_unit) or (original_value, original_unit).
        """
        ref = REFERENCE_RANGES.get(parameter)
        if not ref:
            return value, unit

        standard_unit = ref["unit"]
        normalized_unit = self.normalize_unit(unit)

        if normalized_unit == standard_unit:
            return value, standard_unit

        converted = self.convert_units(parameter, value, normalized_unit, standard_unit)
        if converted is not None:
            return converted, standard_unit

        return value, normalized_unit or unit

    def normalize(self, parameters):
        """
        Normalize a list of parameter dicts.
        Each dict should have: name, value, unit, ref_range (optional).
        Returns list with canonical names and standardized units.
        """
        normalized = []
        for param in parameters:
            canonical = self.normalize_name(param.get("name", ""))
            if canonical is None:
                # Keep original if unrecognized
                canonical = param.get("name", "").strip().lower().replace(" ", "_")

            unit = self.normalize_unit(param.get("unit", ""))
            value = param.get("value")

            if isinstance(value, str):
                try:
                    value = float(value.replace(",", ""))
                except (ValueError, TypeError):
                    value = None

            if value is not None and unit:
                value, unit = self.normalize_to_standard_unit(canonical, value, unit)

            normalized.append({
                "name": canonical,
                "value": value,
                "unit": unit,
                "ref_range": param.get("ref_range", ""),
                "original_name": param.get("name", ""),
            })

        return normalized
