import pdfplumber
import re

# Open the thyroid PDF
pdf = pdfplumber.open('synthetic_reports/patient1_thyroid_20240209_002.pdf')
page = pdf.pages[0]

# Extract tables
tables = page.extract_tables()
print(f"Found {len(tables)} tables\n")

for i, table in enumerate(tables):
    print(f"Table {i+1}:")
    for j, row in enumerate(table):
        print(f"  Row {j}: {row}")
    print()

# Test pattern matching
KNOWN_PARAM_PATTERNS = [
    r'h[ae]moglobin', r'hb\b', r'hgb', r'rbc', r'wbc', r'platelet', r'plt',
    r'hematocrit', r'hct', r'pcv', r'mcv', r'mch\b', r'mchc', r'rdw',
    r'neutrophil', r'lymphocyte', r'monocyte', r'eosinophil', r'basophil',
    r'esr\b', r'tsh', r't3\b', r't4\b', r'free t[34]', r'ft[34]',
    r'triiodothyronine', r'thyroxine', r'total t3', r'total t4',
    r'serum t3', r'serum t4', r'free triiodothyronine', r'free thyroxine',
]

param_patterns = [re.compile(p, re.IGNORECASE) for p in KNOWN_PARAM_PATTERNS]

test_names = ['TSH', 'Triiodothyronine', 'Thyroxine', 'FT3', 'FT4']
print("\nPattern matching test:")
for name in test_names:
    matches = [p.pattern for p in param_patterns if p.search(name)]
    print(f"  {name}: {matches if matches else 'NO MATCH'}")
