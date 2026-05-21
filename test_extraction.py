from extractor import BloodReportExtractor
from normalizer import ParameterNormalizer
from analyzer import TrendAnalyzer

# Test extraction
extractor = BloodReportExtractor()
normalizer = ParameterNormalizer()
analyzer = TrendAnalyzer()

# Extract from a test file
report = extractor.extract_from_pdf('synthetic_reports/patient1_cbc_20240209_001.pdf')
print(f"✅ Extracted {len(report['parameters'])} raw parameters")
print(f"Date: {report['date']}")

# Normalize
report['parameters'] = normalizer.normalize(report['parameters'])
print(f"✅ Normalized to {len(report['parameters'])} parameters")

if report['parameters']:
    print(f"\nFirst parameter:")
    print(f"  Name: {report['parameters'][0]['name']}")
    print(f"  Value: {report['parameters'][0]['value']}")
    print(f"  Unit: {report['parameters'][0]['unit']}")
    print(f"  Status: {report['parameters'][0].get('status', 'N/A')}")

# Test with multiple reports
reports = []
for i in range(1, 4):
    pdf_path = f'synthetic_reports/patient1_cbc_20240209_00{i}.pdf'
    try:
        r = extractor.extract_from_pdf(pdf_path)
        r['parameters'] = normalizer.normalize(r['parameters'])
        reports.append(r)
        print(f"✅ Processed {pdf_path}")
    except Exception as e:
        print(f"❌ Error with {pdf_path}: {e}")

if reports:
    df = analyzer.analyze(reports)
    print(f"\n✅ Created DataFrame with {len(df)} rows")
    print(f"Parameters tracked: {df['parameter'].unique().tolist()[:5]}...")
    
    flags = analyzer.flag_trends(df)
    print(f"✅ Generated {len(flags)} clinical flags")
