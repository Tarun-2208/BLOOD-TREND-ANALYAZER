import sys
from extractor import BloodReportExtractor
from normalizer import ParameterNormalizer

# Test with the uploaded files
extractor = BloodReportExtractor()
normalizer = ParameterNormalizer()

test_files = [
    'MGB1625166_184505_copy.pdf',
    'health-checkup-report-1742058019090 (1).pdf'
]

for filename in test_files:
    try:
        print(f"\n{'='*60}")
        print(f"Testing: {filename}")
        print('='*60)
        
        report = extractor.extract_from_pdf(filename)
        print(f"Date extracted: {report.get('date')}")
        print(f"Lab name: {report.get('lab_name')}")
        print(f"Raw parameters extracted: {len(report.get('parameters', []))}")
        
        if report.get('parameters'):
            print("\nRaw parameters:")
            for p in report['parameters'][:10]:  # Show first 10
                print(f"  - {p.get('name')}: {p.get('value')} {p.get('unit')}")
        
        # Normalize
        report['parameters'] = normalizer.normalize(report['parameters'])
        print(f"\nNormalized parameters: {len(report['parameters'])}")
        
        if report['parameters']:
            print("\nNormalized parameters:")
            for p in report['parameters'][:10]:
                print(f"  - {p.get('name')}: {p.get('value')} {p.get('unit')} [{p.get('status')}]")
        else:
            print("\n⚠️ No parameters after normalization!")
            
    except FileNotFoundError:
        print(f"❌ File not found: {filename}")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
