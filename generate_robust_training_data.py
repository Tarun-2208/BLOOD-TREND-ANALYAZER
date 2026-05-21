"""
Generate robust NER training data from real-world PDF patterns
"""
import json
import random

# Real-world patterns from TATA 1mg, Metropolis, Thyrocare, etc.
training_examples = []

# Pattern 1: TATA 1mg format - "Name Value Unit RefRange Method"
tata_examples = [
    ("Hemoglobin 15.3 g/dL 13.0-17.0 Spectrophotometry", 
     [(0, 10, "LAB_PARAM"), (11, 15, "LAB_VALUE"), (16, 20, "LAB_UNIT"), (21, 30, "REF_RANGE")]),
    
    ("RBC 5.21 mili/cu.mm 4.5 - 5.5 Impedence",
     [(0, 3, "LAB_PARAM"), (4, 8, "LAB_VALUE"), (9, 21, "LAB_UNIT"), (22, 31, "REF_RANGE")]),
    
    ("Total Leucocyte Count 6.65 10^3/µL 4 - 10 Impedance",
     [(0, 22, "LAB_PARAM"), (23, 27, "LAB_VALUE"), (28, 35, "LAB_UNIT"), (36, 42, "REF_RANGE")]),
    
    ("HCT 45.7 % 40 - 50 Calculated",
     [(0, 3, "LAB_PARAM"), (4, 8, "LAB_VALUE"), (9, 10, "LAB_UNIT"), (11, 18, "REF_RANGE")]),
    
    ("MCV 87.7 fL 83 - 101 Calculated",
     [(0, 3, "LAB_PARAM"), (4, 8, "LAB_VALUE"), (9, 11, "LAB_UNIT"), (12, 20, "REF_RANGE")]),
    
    ("MCH 29.3 pg 27 - 32 Calculated",
     [(0, 3, "LAB_PARAM"), (4, 8, "LAB_VALUE"), (9, 11, "LAB_UNIT"), (12, 19, "REF_RANGE")]),
    
    ("MCHC 33.4 g/dL 31.5 - 34.5 Calculated",
     [(0, 4, "LAB_PARAM"), (5, 9, "LAB_VALUE"), (10, 14, "LAB_UNIT"), (15, 27, "REF_RANGE")]),
    
    ("RDW-CV 12.6 % 11.5-14 Calculated",
     [(0, 6, "LAB_PARAM"), (7, 11, "LAB_VALUE"), (12, 13, "LAB_UNIT"), (14, 22, "REF_RANGE")]),
    
    ("Neutrophils 49.1 % 40-80 DHSS/Microscopy",
     [(0, 11, "LAB_PARAM"), (12, 16, "LAB_VALUE"), (17, 18, "LAB_UNIT"), (19, 24, "REF_RANGE")]),
    
    ("Lymphocytes 37.5 % 20-40 DHSS/Microscopy",
     [(0, 11, "LAB_PARAM"), (12, 16, "LAB_VALUE"), (17, 18, "LAB_UNIT"), (19, 24, "REF_RANGE")]),
    
    ("Monocytes 9.2 % 2-10 DHSS/Microscopy",
     [(0, 9, "LAB_PARAM"), (10, 13, "LAB_VALUE"), (14, 15, "LAB_UNIT"), (16, 20, "REF_RANGE")]),
    
    ("Eosinophils 4.1 % 1-6 DHSS/Microscopy",
     [(0, 11, "LAB_PARAM"), (12, 15, "LAB_VALUE"), (16, 17, "LAB_UNIT"), (18, 21, "REF_RANGE")]),
    
    ("Platelet Count 242.0 ×10³/µL 150.0 - 400.0 Impedance",
     [(0, 14, "LAB_PARAM"), (15, 20, "LAB_VALUE"), (21, 28, "LAB_UNIT"), (29, 42, "REF_RANGE")]),
    
    ("TSH 2.45 µIU/mL 0.4-4.0 CLIA",
     [(0, 3, "LAB_PARAM"), (4, 8, "LAB_VALUE"), (9, 16, "LAB_UNIT"), (17, 24, "REF_RANGE")]),
    
    ("Free T3 3.2 pg/mL 2.3-4.2 CLIA",
     [(0, 7, "LAB_PARAM"), (8, 11, "LAB_VALUE"), (12, 17, "LAB_UNIT"), (18, 25, "REF_RANGE")]),
    
    ("Free T4 1.1 ng/dL 0.8-1.8 CLIA",
     [(0, 7, "LAB_PARAM"), (8, 11, "LAB_VALUE"), (12, 17, "LAB_UNIT"), (18, 25, "REF_RANGE")]),
    
    ("Total Cholesterol 198 mg/dL <200 Enzymatic",
     [(0, 17, "LAB_PARAM"), (18, 21, "LAB_VALUE"), (22, 27, "LAB_UNIT"), (28, 32, "REF_RANGE")]),
    
    ("LDL Cholesterol 115 mg/dL <100 Calculated",
     [(0, 15, "LAB_PARAM"), (16, 19, "LAB_VALUE"), (20, 25, "LAB_UNIT"), (26, 30, "REF_RANGE")]),
    
    ("HDL Cholesterol 52 mg/dL >40 Enzymatic",
     [(0, 15, "LAB_PARAM"), (16, 18, "LAB_VALUE"), (19, 24, "LAB_UNIT"), (25, 28, "REF_RANGE")]),
    
    ("Triglycerides 145 mg/dL <150 Enzymatic",
     [(0, 13, "LAB_PARAM"), (14, 17, "LAB_VALUE"), (18, 23, "LAB_UNIT"), (24, 28, "REF_RANGE")]),
    
    ("SGOT 28 U/L 10-40 Kinetic",
     [(0, 4, "LAB_PARAM"), (5, 7, "LAB_VALUE"), (8, 11, "LAB_UNIT"), (12, 17, "REF_RANGE")]),
    
    ("SGPT 32 U/L 10-40 Kinetic",
     [(0, 4, "LAB_PARAM"), (5, 7, "LAB_VALUE"), (8, 11, "LAB_UNIT"), (12, 17, "REF_RANGE")]),
    
    ("Bilirubin Total 0.8 mg/dL 0.2-1.2 Diazo",
     [(0, 15, "LAB_PARAM"), (16, 19, "LAB_VALUE"), (20, 25, "LAB_UNIT"), (26, 33, "REF_RANGE")]),
    
    ("Bilirubin Direct 0.3 mg/dL 0.0-0.3 Diazo",
     [(0, 16, "LAB_PARAM"), (17, 20, "LAB_VALUE"), (21, 26, "LAB_UNIT"), (27, 34, "REF_RANGE")]),
    
    ("Alkaline Phosphatase 78 U/L 40-125 Kinetic",
     [(0, 20, "LAB_PARAM"), (21, 23, "LAB_VALUE"), (24, 27, "LAB_UNIT"), (28, 34, "REF_RANGE")]),
    
    ("Total Protein 7.2 g/dL 6.0-8.0 Biuret",
     [(0, 13, "LAB_PARAM"), (14, 17, "LAB_VALUE"), (18, 22, "LAB_UNIT"), (23, 30, "REF_RANGE")]),
    
    ("Albumin 4.1 g/dL 3.5-5.0 BCG",
     [(0, 7, "LAB_PARAM"), (8, 11, "LAB_VALUE"), (12, 16, "LAB_UNIT"), (17, 24, "REF_RANGE")]),
    
    ("Globulin 3.1 g/dL 2.0-3.5 Calculated",
     [(0, 8, "LAB_PARAM"), (9, 12, "LAB_VALUE"), (13, 17, "LAB_UNIT"), (18, 25, "REF_RANGE")]),
    
    ("Fasting Glucose 95 mg/dL 70-100 GOD-POD",
     [(0, 15, "LAB_PARAM"), (16, 18, "LAB_VALUE"), (19, 24, "LAB_UNIT"), (25, 31, "REF_RANGE")]),
    
    ("HbA1c 5.4 % 4.0-5.6 HPLC",
     [(0, 5, "LAB_PARAM"), (6, 9, "LAB_VALUE"), (10, 11, "LAB_UNIT"), (12, 19, "REF_RANGE")]),
    
    ("Serum Creatinine 0.9 mg/dL 0.6-1.2 Jaffe",
     [(0, 16, "LAB_PARAM"), (17, 20, "LAB_VALUE"), (21, 26, "LAB_UNIT"), (27, 34, "REF_RANGE")]),
    
    ("Blood Urea 28 mg/dL 15-40 Urease",
     [(0, 10, "LAB_PARAM"), (11, 13, "LAB_VALUE"), (14, 19, "LAB_UNIT"), (20, 25, "REF_RANGE")]),
    
    ("Uric Acid 5.2 mg/dL 3.5-7.2 Uricase",
     [(0, 9, "LAB_PARAM"), (10, 13, "LAB_VALUE"), (14, 19, "LAB_UNIT"), (20, 27, "REF_RANGE")]),
    
    ("Vitamin D 32 ng/mL 30-100 CLIA",
     [(0, 9, "LAB_PARAM"), (10, 12, "LAB_VALUE"), (13, 18, "LAB_UNIT"), (19, 25, "REF_RANGE")]),
    
    ("Vitamin B12 450 pg/mL 200-900 CLIA",
     [(0, 11, "LAB_PARAM"), (12, 15, "LAB_VALUE"), (16, 21, "LAB_UNIT"), (22, 29, "REF_RANGE")]),
    
    ("Serum Iron 85 µg/dL 50-170 Colorimetric",
     [(0, 10, "LAB_PARAM"), (11, 13, "LAB_VALUE"), (14, 19, "LAB_UNIT"), (20, 26, "REF_RANGE")]),
    
    ("Ferritin 125 ng/mL 30-400 CLIA",
     [(0, 8, "LAB_PARAM"), (9, 12, "LAB_VALUE"), (13, 18, "LAB_UNIT"), (19, 25, "REF_RANGE")]),
]

# Pattern 2: Table format with multiple spaces
table_examples = [
    ("Hemoglobin    11.8    g/dL    12.0 - 17.5",
     [(0, 10, "LAB_PARAM"), (14, 18, "LAB_VALUE"), (22, 26, "LAB_UNIT"), (30, 41, "REF_RANGE")]),
    
    ("RBC Count    4.57    million/µL    4.0 - 5.9",
     [(0, 9, "LAB_PARAM"), (13, 17, "LAB_VALUE"), (21, 31, "LAB_UNIT"), (35, 44, "REF_RANGE")]),
    
    ("TLC    27.1    ×10³/µL    4.0 - 11.0",
     [(0, 3, "LAB_PARAM"), (7, 11, "LAB_VALUE"), (15, 22, "LAB_UNIT"), (26, 36, "REF_RANGE")]),
]

# Pattern 3: Key-value format
kv_examples = [
    ("Hemoglobin: 13.5 g/dL",
     [(0, 10, "LAB_PARAM"), (12, 16, "LAB_VALUE"), (17, 21, "LAB_UNIT")]),
    
    ("TSH - 2.8 µIU/mL",
     [(0, 3, "LAB_PARAM"), (6, 9, "LAB_VALUE"), (10, 16, "LAB_UNIT")]),
    
    ("Cholesterol = 185 mg/dL",
     [(0, 11, "LAB_PARAM"), (14, 17, "LAB_VALUE"), (18, 23, "LAB_UNIT")]),
]

# Combine all examples
all_examples = tata_examples + table_examples + kv_examples

# Convert to spaCy format
training_data = []
for text, entities in all_examples:
    training_data.append([text, {"entities": entities}])

# Save to file
output_file = 'training_data/ner_training_data_robust.json'
with open(output_file, 'w', encoding='utf-8') as f:
    json.dump(training_data, f, indent=2, ensure_ascii=False)

print(f"✅ Generated {len(training_data)} robust training examples")
print(f"📁 Saved to: {output_file}")
print(f"\nBreakdown:")
print(f"  • TATA 1mg format: {len(tata_examples)} examples")
print(f"  • Table format: {len(table_examples)} examples")
print(f"  • Key-value format: {len(kv_examples)} examples")
