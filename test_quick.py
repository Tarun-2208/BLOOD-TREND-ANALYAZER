from extractor import BloodReportExtractor
import json

ext = BloodReportExtractor()
result = ext.extract_from_pdf('synthetic_reports/patient1_cbc_20240209_001.pdf')

print(f"Date: {result['date']}")
print(f"Lab: {result['lab_name']}")
print(f"Parameters extracted: {len(result['parameters'])}")
print("\nFirst 3 parameters:")
for p in result['parameters'][:3]:
    print(f"  {p['name']}: {p['value']} {p['unit']}")
