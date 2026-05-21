from extractor import BloodReportExtractor
import json

ext = BloodReportExtractor()

# Test thyroid report
result = ext.extract_from_pdf('synthetic_reports/patient1_thyroid_20240209_002.pdf')
print(f"Extracted: {len(result['parameters'])} parameters")
for p in result['parameters']:
    print(f"  {p['name']}: {p['value']} {p['unit']}")

# Check ground truth
with open('ground_truth/ground_truth.json') as f:
    gt = json.load(f)

gt_params = gt['patient1_thyroid_20240209_002.pdf']['parameters']
print(f"\nGround truth: {len(gt_params)} parameters")
for p in gt_params:
    print(f"  {p['display_name']}: {p['value']} {p['unit']}")
