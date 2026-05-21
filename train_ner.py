"""
spaCy NER Training Script
Generates training data from synthetic clinical text patterns and trains a custom NER model
for blood report parameter extraction. Integrates MIMIC-III clinical lab data for richer
training examples.

Entity labels:
- LAB_PARAM: Laboratory parameter name (e.g., "Hemoglobin", "TSH")
- LAB_VALUE: Numeric value (e.g., "12.5", "4.2")
- LAB_UNIT: Unit of measurement (e.g., "g/dL", "µIU/mL")
- REF_RANGE: Reference range (e.g., "13.0 - 17.0")
"""

import random
import json
import csv
import spacy
from spacy.tokens import DocBin
from spacy.training import Example
from pathlib import Path
import warnings
warnings.filterwarnings("ignore")

# ── Training data templates ─────────────────────────────────────────

# Parameter definitions: (display_names, value_range, units, ref_ranges)
PARAM_DEFS = {
    "hemoglobin": {
        "names": ["Hemoglobin", "Hb", "HGB", "Haemoglobin", "Hemoglobin (Hb)"],
        "range": (7.0, 20.0), "units": ["g/dL", "g/dl", "gm/dl"],
        "ref": ["13.0 - 17.0", "12.0 - 15.5", "13.0-17.5"],
    },
    "rbc_count": {
        "names": ["RBC Count", "RBC", "Red Blood Cell Count", "Total RBC Count", "Erythrocyte Count"],
        "range": (2.5, 7.5), "units": ["million/µL", "mill/cumm", "x10^6/uL"],
        "ref": ["4.5 - 5.5", "4.0 - 5.9"],
    },
    "wbc_count": {
        "names": ["WBC Count", "WBC", "White Blood Cell Count", "Total WBC Count",
                  "Total Leucocyte Count", "TLC"],
        "range": (2.0, 25.0), "units": ["×10³/µL", "thou/cumm", "cells/cumm", "x10^3/uL"],
        "ref": ["4.0 - 11.0", "4000 - 11000"],
    },
    "platelet_count": {
        "names": ["Platelet Count", "Platelets", "PLT", "Thrombocyte Count"],
        "range": (50.0, 600.0), "units": ["×10³/µL", "thou/cumm", "lakh/cumm"],
        "ref": ["150 - 400", "150.0 - 400.0"],
    },
    "hematocrit": {
        "names": ["Hematocrit", "HCT", "PCV", "Packed Cell Volume"],
        "range": (20.0, 65.0), "units": ["%"],
        "ref": ["36.0 - 54.0", "38.0 - 54.0"],
    },
    "mcv": {
        "names": ["MCV", "Mean Corpuscular Volume"],
        "range": (60.0, 120.0), "units": ["fL", "fl"],
        "ref": ["80.0 - 100.0", "80 - 100"],
    },
    "mch": {
        "names": ["MCH", "Mean Corpuscular Hemoglobin", "Mean Corpuscular Haemoglobin"],
        "range": (20.0, 40.0), "units": ["pg"],
        "ref": ["27.0 - 33.0", "27 - 33"],
    },
    "mchc": {
        "names": ["MCHC", "Mean Corpuscular Hemoglobin Concentration"],
        "range": (28.0, 40.0), "units": ["g/dL", "g/dl"],
        "ref": ["32.0 - 36.0"],
    },
    "rdw": {
        "names": ["RDW", "RDW-CV", "Red Cell Distribution Width"],
        "range": (8.0, 22.0), "units": ["%"],
        "ref": ["11.5 - 14.5"],
    },
    "neutrophils": {
        "names": ["Neutrophils", "Neutrophil", "Segmented Neutrophils", "Polymorphs"],
        "range": (20.0, 90.0), "units": ["%"],
        "ref": ["40 - 70", "40.0 - 70.0"],
    },
    "lymphocytes": {
        "names": ["Lymphocytes", "Lymphocyte", "Lymphs"],
        "range": (5.0, 60.0), "units": ["%"],
        "ref": ["20 - 40", "20.0 - 40.0"],
    },
    "monocytes": {
        "names": ["Monocytes", "Monocyte"],
        "range": (0.0, 15.0), "units": ["%"],
        "ref": ["2 - 8", "2.0 - 8.0"],
    },
    "eosinophils": {
        "names": ["Eosinophils", "Eosinophil"],
        "range": (0.0, 12.0), "units": ["%"],
        "ref": ["1 - 4", "1.0 - 4.0"],
    },
    "basophils": {
        "names": ["Basophils", "Basophil"],
        "range": (0.0, 3.0), "units": ["%"],
        "ref": ["0 - 1", "0.0 - 1.0"],
    },
    "esr": {
        "names": ["ESR", "Erythrocyte Sedimentation Rate", "Sed Rate"],
        "range": (0.0, 80.0), "units": ["mm/hr", "mm/1st hr"],
        "ref": ["0 - 20", "0 - 15"],
    },
    "tsh": {
        "names": ["TSH", "Thyroid Stimulating Hormone", "Serum TSH",
                  "TSH (Ultrasensitive)", "TSH Ultrasensitive"],
        "range": (0.01, 30.0), "units": ["µIU/mL", "uIU/mL", "mIU/L"],
        "ref": ["0.4 - 4.0", "0.35 - 4.94"],
    },
    "t3": {
        "names": ["T3", "Triiodothyronine", "Total T3"],
        "range": (40.0, 350.0), "units": ["ng/dL", "ng/dl"],
        "ref": ["80 - 200"],
    },
    "t4": {
        "names": ["T4", "Thyroxine", "Total T4"],
        "range": (1.0, 20.0), "units": ["µg/dL", "ug/dL"],
        "ref": ["5.0 - 12.0"],
    },
    "free_t3": {
        "names": ["Free T3", "FT3", "Free Triiodothyronine"],
        "range": (1.0, 7.0), "units": ["pg/mL", "pg/ml"],
        "ref": ["2.0 - 4.4"],
    },
    "free_t4": {
        "names": ["Free T4", "FT4", "Free Thyroxine"],
        "range": (0.3, 4.0), "units": ["ng/dL", "ng/dl"],
        "ref": ["0.8 - 1.8"],
    },
    "total_cholesterol": {
        "names": ["Total Cholesterol", "Cholesterol", "Cholesterol Total", "Serum Cholesterol"],
        "range": (100.0, 350.0), "units": ["mg/dL", "mg/dl"],
        "ref": ["< 200", "0 - 200"],
    },
    "ldl_cholesterol": {
        "names": ["LDL Cholesterol", "LDL", "LDL-C", "LDL Direct",
                  "Low Density Lipoprotein"],
        "range": (30.0, 250.0), "units": ["mg/dL", "mg/dl"],
        "ref": ["< 100", "0 - 100"],
    },
    "hdl_cholesterol": {
        "names": ["HDL Cholesterol", "HDL", "HDL-C", "High Density Lipoprotein"],
        "range": (20.0, 100.0), "units": ["mg/dL", "mg/dl"],
        "ref": ["40 - 90", "> 40"],
    },
    "triglycerides": {
        "names": ["Triglycerides", "Triglyceride", "TG", "Serum Triglycerides"],
        "range": (30.0, 500.0), "units": ["mg/dL", "mg/dl"],
        "ref": ["< 150", "0 - 150"],
    },
    "sgot_ast": {
        "names": ["SGOT", "AST", "SGOT/AST", "SGOT (AST)",
                  "Aspartate Aminotransferase", "AST/SGOT"],
        "range": (5.0, 200.0), "units": ["U/L", "u/L", "IU/L"],
        "ref": ["5 - 40", "0 - 40"],
    },
    "sgpt_alt": {
        "names": ["SGPT", "ALT", "SGPT/ALT", "SGPT (ALT)",
                  "Alanine Aminotransferase", "ALT/SGPT"],
        "range": (5.0, 250.0), "units": ["U/L", "u/L", "IU/L"],
        "ref": ["7 - 56", "0 - 40"],
    },
    "alkaline_phosphatase": {
        "names": ["Alkaline Phosphatase", "ALP", "Alk Phos"],
        "range": (20.0, 400.0), "units": ["U/L", "u/L", "IU/L"],
        "ref": ["44 - 147"],
    },
    "total_bilirubin": {
        "names": ["Total Bilirubin", "Bilirubin Total", "Bilirubin (Total)",
                  "Serum Bilirubin", "T. Bilirubin"],
        "range": (0.1, 8.0), "units": ["mg/dL", "mg/dl"],
        "ref": ["0.1 - 1.2"],
    },
    "direct_bilirubin": {
        "names": ["Direct Bilirubin", "Bilirubin Direct", "Conjugated Bilirubin"],
        "range": (0.0, 4.0), "units": ["mg/dL", "mg/dl"],
        "ref": ["0.0 - 0.3"],
    },
    "total_protein": {
        "names": ["Total Protein", "Serum Total Protein"],
        "range": (4.0, 10.0), "units": ["g/dL", "g/dl", "gm/dl"],
        "ref": ["6.0 - 8.3"],
    },
    "albumin": {
        "names": ["Albumin", "Serum Albumin"],
        "range": (2.0, 6.5), "units": ["g/dL", "g/dl", "gm/dl"],
        "ref": ["3.5 - 5.5"],
    },
    "fasting_glucose": {
        "names": ["Fasting Glucose", "Fasting Blood Sugar", "FBS",
                  "Fasting Blood Glucose", "Glucose Fasting", "Glucose (Fasting)"],
        "range": (40.0, 350.0), "units": ["mg/dL", "mg/dl"],
        "ref": ["70 - 100", "70 - 110"],
    },
    "pp_glucose": {
        "names": ["PP Glucose", "Post Prandial Glucose", "PPBS",
                  "Post Prandial Blood Sugar", "2 Hr PP Glucose", "Glucose (PP)"],
        "range": (60.0, 400.0), "units": ["mg/dL", "mg/dl"],
        "ref": ["70 - 140"],
    },
    "hba1c": {
        "names": ["HbA1c", "Glycated Hemoglobin", "Glycated Haemoglobin",
                  "Glycosylated Hemoglobin", "Hb A1c", "A1C", "Hemoglobin A1c"],
        "range": (3.5, 14.0), "units": ["%"],
        "ref": ["4.0 - 5.6", "< 5.7"],
    },
    "serum_creatinine": {
        "names": ["Serum Creatinine", "Creatinine", "S. Creatinine"],
        "range": (0.3, 8.0), "units": ["mg/dL", "mg/dl"],
        "ref": ["0.6 - 1.2", "0.7 - 1.3"],
    },
    "blood_urea": {
        "names": ["Blood Urea", "Urea", "Serum Urea"],
        "range": (3.0, 80.0), "units": ["mg/dL", "mg/dl"],
        "ref": ["7 - 20"],
    },
    "uric_acid": {
        "names": ["Uric Acid", "Serum Uric Acid", "S. Uric Acid"],
        "range": (1.5, 12.0), "units": ["mg/dL", "mg/dl"],
        "ref": ["3.4 - 7.0"],
    },
    "vitamin_d": {
        "names": ["Vitamin D", "Vit D", "25-OH Vitamin D",
                  "25 Hydroxy Vitamin D", "Vitamin D 25-Hydroxy"],
        "range": (5.0, 120.0), "units": ["ng/mL", "ng/ml"],
        "ref": ["30 - 100"],
    },
    "vitamin_b12": {
        "names": ["Vitamin B12", "Vit B12", "Cyanocobalamin", "B12"],
        "range": (80.0, 1500.0), "units": ["pg/mL", "pg/ml"],
        "ref": ["200 - 900"],
    },
    "ferritin": {
        "names": ["Ferritin", "Serum Ferritin"],
        "range": (5.0, 800.0), "units": ["ng/mL", "ng/ml"],
        "ref": ["20 - 250"],
    },
    "serum_iron": {
        "names": ["Serum Iron", "Iron", "S. Iron"],
        "range": (20.0, 250.0), "units": ["µg/dL", "ug/dL", "mcg/dL"],
        "ref": ["60 - 170"],
    },
}


# Text templates for generating varied training examples
TEMPLATES = [
    # Table-style with columns
    "{name}    {value}    {unit}    {ref}",
    "{name}  {value}  {unit}  ({ref})",
    "{name}         {value} {unit}      {ref}",
    # Key-value style
    "{name} : {value} {unit}",
    "{name}: {value} {unit} ({ref})",
    "{name} - {value} {unit}",
    "{name}: {value} {unit} [{ref}]",
    "{name} = {value} {unit}",
    # Without ref range
    "{name}    {value}    {unit}",
    "{name}: {value} {unit}",
    # With Result label
    "{name}    Result: {value} {unit}    Normal: {ref}",
    "{name}    {value} {unit}    Ref Range: {ref}",
    "{name}    {value} {unit}    Reference: {ref}",
]


def generate_mimic_training_data(max_samples=2000):
    """Generate NER training data from MIMIC-III lab events data."""
    mimic_dir = Path("datasets/mimic3_demo")
    labitems_file = mimic_dir / "D_LABITEMS.csv"
    labevents_file = mimic_dir / "LABEVENTS.csv"

    if not labitems_file.exists() or not labevents_file.exists():
        print("  MIMIC-III data not found, skipping...")
        return []

    # Map of MIMIC itemids to our param names for blood-relevant items
    MIMIC_BLOOD_ITEMS = {}

    # Load D_LABITEMS to build a mapping of itemid -> (label, fluid, category)
    item_lookup = {}
    with open(labitems_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            itemid = row['itemid']
            label = row['label'].strip()
            fluid = row.get('fluid', '').strip()
            category = row.get('category', '').strip()
            item_lookup[itemid] = (label, fluid, category)

    # Map relevant MIMIC blood items to our parameter definitions
    mimic_to_param = {
        '51222': 'hemoglobin', '50811': 'hemoglobin',
        '51279': 'rbc_count',
        '51301': 'wbc_count', '51300': 'wbc_count',
        '51265': 'platelet_count',
        '51221': 'hematocrit', '50810': 'hematocrit',
        '51250': 'mcv', '51248': 'mch', '51249': 'mchc',
        '51277': 'rdw',
        '51256': 'neutrophils', '51244': 'lymphocytes',
        '51254': 'monocytes', '51200': 'eosinophils', '51146': 'basophils',
        '50862': 'albumin', '50976': 'total_protein',
        '50912': 'serum_creatinine', '51006': 'blood_urea',
        '50931': 'fasting_glucose', '50809': 'fasting_glucose',
        '50852': 'hba1c',
        '50907': 'total_cholesterol', '50905': 'ldl_cholesterol',
        '50904': 'hdl_cholesterol', '51000': 'triglycerides',
        '50861': 'sgpt_alt', '50878': 'sgot_ast',
        '50863': 'alkaline_phosphatase',
        '50885': 'total_bilirubin', '50883': 'direct_bilirubin',
        '50993': 'tsh', '50994': 't4', '50995': 'free_t4',
        '51001': 't3',
        '50924': 'ferritin', '50952': 'serum_iron',
        '51007': 'uric_acid',
        '50971': 'potassium', '50983': 'sodium', '50902': 'chloride',
        '50960': 'magnesium', '50970': 'phosphate',
        '50882': 'bicarbonate', '50893': 'calcium',
    }

    # Extra params from MIMIC not in PARAM_DEFS — add inline with safe defaults
    extra_param_defs = {
        'potassium': {'names': ['Potassium', 'K+', 'Serum Potassium'], 'units': ['mEq/L', 'mmol/L'], 'ref': ['3.5 - 5.0']},
        'sodium': {'names': ['Sodium', 'Na+', 'Serum Sodium'], 'units': ['mEq/L', 'mmol/L'], 'ref': ['136 - 145']},
        'chloride': {'names': ['Chloride', 'Cl-', 'Serum Chloride'], 'units': ['mEq/L', 'mmol/L'], 'ref': ['98 - 106']},
        'magnesium': {'names': ['Magnesium', 'Mg', 'Serum Magnesium'], 'units': ['mg/dL', 'mEq/L'], 'ref': ['1.7 - 2.2']},
        'phosphate': {'names': ['Phosphate', 'Phosphorus', 'Serum Phosphate'], 'units': ['mg/dL'], 'ref': ['2.5 - 4.5']},
        'bicarbonate': {'names': ['Bicarbonate', 'HCO3', 'Serum Bicarbonate'], 'units': ['mEq/L', 'mmol/L'], 'ref': ['22 - 29']},
        'calcium': {'names': ['Calcium', 'Ca', 'Calcium Total', 'Serum Calcium'], 'units': ['mg/dL'], 'ref': ['8.5 - 10.5']},
    }

    mimic_templates = [
        "{name}    {value}    {unit}",
        "{name}: {value} {unit}",
        "{name}  {value}  {unit}  ({ref})",
        "{name}    {value} {unit}    Ref: {ref}",
        "{name}    Result: {value} {unit}    Normal: {ref}",
        "{name} = {value} {unit}",
        "{name} - {value} {unit} [{ref}]",
        "{name}: {value} {unit} ({ref})",
    ]

    training_data = []
    events_used = 0

    with open(labevents_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if events_used >= max_samples:
                break

            itemid = row['itemid']
            if itemid not in mimic_to_param:
                continue

            value_str = row.get('value', '').strip()
            valuenum = row.get('valuenum', '').strip()
            unit = row.get('valueuom', '').strip()

            # Skip non-numeric values
            if not valuenum or not unit:
                continue
            try:
                float(valuenum)
            except ValueError:
                continue

            param_key = mimic_to_param[itemid]

            # Get parameter display names and ref ranges
            if param_key in PARAM_DEFS:
                pdef = PARAM_DEFS[param_key]
                name = random.choice(pdef['names'])
                ref = random.choice(pdef['ref'])
            elif param_key in extra_param_defs:
                pdef = extra_param_defs[param_key]
                name = random.choice(pdef['names'])
                ref = random.choice(pdef['ref'])
                # Use the actual MIMIC unit if available
                if unit:
                    pass  # keep original unit
                else:
                    unit = random.choice(pdef['units'])
            else:
                continue

            # Sometimes use the MIMIC label directly for variety
            if random.random() < 0.3 and itemid in item_lookup:
                mimic_label = item_lookup[itemid][0]
                if len(mimic_label) > 2 and mimic_label.upper() != 'H':
                    name = mimic_label

            template = random.choice(mimic_templates)
            text = template.format(name=name, value=valuenum, unit=unit, ref=ref)

            # Build entity spans
            entities = []
            name_start = text.find(name)
            if name_start >= 0:
                entities.append((name_start, name_start + len(name), "LAB_PARAM"))

            val_start = text.find(valuenum, name_start + len(name) if name_start >= 0 else 0)
            if val_start >= 0:
                entities.append((val_start, val_start + len(valuenum), "LAB_VALUE"))

            unit_start = text.find(unit, val_start + len(valuenum) if val_start >= 0 else 0)
            if unit_start >= 0:
                entities.append((unit_start, unit_start + len(unit), "LAB_UNIT"))

            ref_start = text.find(ref, unit_start + len(unit) if unit_start >= 0 else 0)
            if ref_start >= 0:
                entities.append((ref_start, ref_start + len(ref), "REF_RANGE"))

            # Verify no overlapping entities
            entities.sort(key=lambda x: x[0])
            valid = True
            for i in range(1, len(entities)):
                if entities[i][0] < entities[i - 1][1]:
                    valid = False
                    break

            if valid and len(entities) >= 2:
                training_data.append((text, {"entities": entities}))
                events_used += 1

    print(f"  Generated {len(training_data)} training examples from MIMIC-III data")
    return training_data


def generate_training_data(n_samples=3000):
    """Generate NER training data from parameter definitions and templates."""
    training_data = []

    for _ in range(n_samples):
        # Pick a random parameter and template
        param_key = random.choice(list(PARAM_DEFS.keys()))
        param_def = PARAM_DEFS[param_key]

        name = random.choice(param_def["names"])
        low, high = param_def["range"]
        value = round(random.uniform(low, high), 1)
        value_str = str(value)
        unit = random.choice(param_def["units"])
        ref = random.choice(param_def["ref"])

        template = random.choice(TEMPLATES)
        text = template.format(name=name, value=value_str, unit=unit, ref=ref)

        # Build entity spans
        entities = []

        # Find parameter name span
        name_start = text.find(name)
        if name_start >= 0:
            entities.append((name_start, name_start + len(name), "LAB_PARAM"))

        # Find value span
        val_start = text.find(value_str, name_start + len(name) if name_start >= 0 else 0)
        if val_start >= 0:
            entities.append((val_start, val_start + len(value_str), "LAB_VALUE"))

        # Find unit span
        unit_start = text.find(unit, val_start + len(value_str) if val_start >= 0 else 0)
        if unit_start >= 0:
            entities.append((unit_start, unit_start + len(unit), "LAB_UNIT"))

        # Find ref range span (if present in text)
        ref_start = text.find(ref, unit_start + len(unit) if unit_start >= 0 else 0)
        if ref_start >= 0:
            entities.append((ref_start, ref_start + len(ref), "REF_RANGE"))

        # Verify no overlapping entities
        entities.sort(key=lambda x: x[0])
        valid = True
        for i in range(1, len(entities)):
            if entities[i][0] < entities[i - 1][1]:
                valid = False
                break

        if valid and len(entities) >= 2:
            training_data.append((text, {"entities": entities}))

    return training_data


def train_ner_model(training_data, output_dir="models/blood_report_ner", n_iter=30):
    """Train a spaCy NER model on the generated data."""
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    # Create blank model or load base
    try:
        nlp = spacy.load("en_core_web_sm")
        print("Loaded en_core_web_sm as base model")
    except OSError:
        nlp = spacy.blank("en")
        print("Using blank English model")

    # Add NER pipe
    if "ner" not in nlp.pipe_names:
        ner = nlp.add_pipe("ner", last=True)
    else:
        ner = nlp.get_pipe("ner")

    # Add labels
    for label in ["LAB_PARAM", "LAB_VALUE", "LAB_UNIT", "REF_RANGE"]:
        ner.add_label(label)

    # Prepare training examples
    print(f"Preparing {len(training_data)} training examples...")

    # Disable other pipes during training
    other_pipes = [pipe for pipe in nlp.pipe_names if pipe != "ner"]
    unaffected_pipes = nlp.select_pipes(disable=other_pipes)

    # Training loop
    optimizer = nlp.resume_training() if "ner" in nlp.pipe_names else nlp.begin_training()

    print(f"Training for {n_iter} iterations...")
    best_loss = float('inf')

    for iteration in range(n_iter):
        random.shuffle(training_data)
        losses = {}

        # Batch the training data
        batch_size = 32
        for i in range(0, len(training_data), batch_size):
            batch = training_data[i:i + batch_size]
            examples = []

            for text, annotations in batch:
                try:
                    doc = nlp.make_doc(text)
                    example = Example.from_dict(doc, annotations)
                    examples.append(example)
                except Exception:
                    continue

            if examples:
                try:
                    nlp.update(examples, drop=0.35, sgd=optimizer, losses=losses)
                except Exception as e:
                    continue

        ner_loss = losses.get("ner", 0)
        if (iteration + 1) % 5 == 0:
            print(f"  Iteration {iteration + 1}/{n_iter} - NER Loss: {ner_loss:.4f}")

        if ner_loss < best_loss:
            best_loss = ner_loss

    unaffected_pipes.restore()

    # Save model
    nlp.to_disk(output_path)
    print(f"\nModel saved to {output_path}")
    print(f"Best NER loss: {best_loss:.4f}")

    return nlp


def test_model(model_path="models/blood_report_ner"):
    """Quick test of the trained model."""
    nlp = spacy.load(model_path)

    test_texts = [
        "Hemoglobin    12.5    g/dL    13.0 - 17.0",
        "TSH: 4.5 µIU/mL (0.4 - 4.0)",
        "Fasting Blood Sugar    98    mg/dL    70 - 100",
        "HbA1c: 6.8 %",
        "Total Cholesterol  210  mg/dL  (< 200)",
        "SGPT/ALT    45    U/L    7 - 56",
        "Serum Creatinine: 1.1 mg/dL [0.6 - 1.2]",
        "Vitamin D    18.5    ng/mL    30 - 100",
    ]

    print("\n── NER Model Test Results ──")
    for text in test_texts:
        doc = nlp(text)
        entities = [(ent.text, ent.label_) for ent in doc.ents]
        print(f"\n  Input:    {text}")
        print(f"  Entities: {entities}")


if __name__ == "__main__":
    print("=" * 60)
    print("Blood Report NER Training (Synthetic + MIMIC-III + Robust)")
    print("=" * 60)

    # Step 1: Generate synthetic training data
    print("\n[1/5] Generating synthetic training data...")
    synthetic_data = generate_training_data(n_samples=3000)
    print(f"  Generated {len(synthetic_data)} synthetic training examples")

    # Step 2: Generate MIMIC-III training data
    print("\n[2/5] Generating MIMIC-III training data...")
    mimic_data = generate_mimic_training_data(max_samples=2000)

    # Step 3: Load robust real-world training data
    print("\n[3/5] Loading robust real-world training data...")
    robust_data = []
    robust_file = Path("training_data/ner_training_data_robust.json")
    if robust_file.exists():
        with open(robust_file, 'r', encoding='utf-8') as f:
            robust_data = json.load(f)
        print(f"  Loaded {len(robust_data)} robust real-world examples")
    else:
        print("  No robust training data found, skipping...")

    # Combine datasets with emphasis on robust data (duplicate it for more weight)
    data = synthetic_data + mimic_data + (robust_data * 20)  # 20x weight for real-world patterns
    random.shuffle(data)
    print(f"\n  Total combined training examples: {len(data)}")
    print(f"    • Synthetic: {len(synthetic_data)}")
    print(f"    • MIMIC-III: {len(mimic_data)}")
    print(f"    • Robust (weighted 20x): {len(robust_data) * 20}")

    # Save training data
    data_dir = Path("training_data")
    data_dir.mkdir(exist_ok=True)

    serializable = [(text, {"entities": ents["entities"]}) for text, ents in data]
    with open(data_dir / "ner_training_data.json", 'w') as f:
        json.dump(serializable, f, indent=2)
    print(f"  Saved to {data_dir / 'ner_training_data.json'}")

    # Step 4: Train model
    print("\n[4/5] Training NER model...")
    model = train_ner_model(data, n_iter=40)  # More iterations for better learning

    # Step 5: Test
    print("\n[5/5] Testing model...")
    test_model()

    print("\n" + "=" * 60)
    print("Training complete!")
    print("=" * 60)

