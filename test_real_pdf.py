from extractor import BloodReportExtractor

ext = BloodReportExtractor()

print("=" * 70)
print("Testing Real-World PDF Extraction")
print("=" * 70)

# Test first PDF
print("\n1. MGB1625166_184505_copy.pdf")
result1 = ext.extract_from_pdf('MGB1625166_184505_copy.pdf')
print(f"   Date: {result1['date']}")
print(f"   Lab: {result1['lab_name']}")
print(f"   Parameters: {len(result1['parameters'])}")
if result1['parameters']:
    print("\n   First 5 parameters:")
    for p in result1['parameters'][:5]:
        print(f"     • {p['name']}: {p['value']} {p['unit']}")

# Test second PDF
print("\n2. health-checkup-report-1742058019090 (1).pdf")
result2 = ext.extract_from_pdf('health-checkup-report-1742058019090 (1).pdf')
print(f"   Date: {result2['date']}")
print(f"   Lab: {result2['lab_name']}")
print(f"   Parameters: {len(result2['parameters'])}")
if result2['parameters']:
    print("\n   First 5 parameters:")
    for p in result2['parameters'][:5]:
        print(f"     • {p['name']}: {p['value']} {p['unit']}")

print("\n" + "=" * 70)
