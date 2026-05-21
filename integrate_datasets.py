"""
Comprehensive Dataset Integration Script
Integrates MIMIC-III, Indiana X-ray, and lbmaske datasets to enhance the Blood Report Analyzer
"""
import pandas as pd
import json
import os
from pathlib import Path
import xml.etree.ElementTree as ET
from collections import defaultdict

print("=" * 80)
print("🔬 BLOOD REPORT ANALYZER - DATASET INTEGRATION")
print("=" * 80)

# ============================================================================
# DATASET 1: MIMIC-III Clinical Lab Data
# ============================================================================
print("\n📊 DATASET 1: MIMIC-III Clinical Lab Data")
print("-" * 80)

mimic_lab_items = Path("datasets/mimic3_demo/D_LABITEMS.csv")
mimic_lab_events = Path("datasets/mimic3_demo/LABEVENTS.csv")

if mimic_lab_items.exists() and mimic_lab_events.exists():
    # Load lab item definitions
    lab_items_df = pd.read_csv(mimic_lab_items)
    print(f"✓ Loaded {len(lab_items_df)} lab item definitions")
    print(f"  Sample parameters: {', '.join(lab_items_df['label'].head(5).tolist())}")
    
    # Load lab events
    lab_events_df = pd.read_csv(mimic_lab_events)
    print(f"✓ Loaded {len(lab_events_df)} lab events")
    
    # Merge to get parameter names
    mimic_data = lab_events_df.merge(lab_items_df, on='itemid', how='left')
    
    # Extract unique parameters and their value ranges (handle non-numeric values)
    mimic_data['value_numeric'] = pd.to_numeric(mimic_data['value'], errors='coerce')
    param_stats = mimic_data.groupby('label').agg({
        'value_numeric': ['count', 'min', 'max'],
        'valueuom': lambda x: x.mode()[0] if len(x) > 0 and x.mode().size > 0 else ''
    })
    param_stats.columns = ['count', 'min', 'max', 'unit']
    param_stats = param_stats.reset_index()
    
    print(f"✓ Identified {len(param_stats)} unique parameters")
    print(f"  Total measurements: {len(mimic_data):,}")
    
    # Save parameter mappings for normalizer enhancement
    mimic_params = {
        'parameters': lab_items_df[['label', 'fluid', 'category']].to_dict('records'),
        'stats': param_stats.to_dict('records')
    }
    
    with open('datasets/mimic3_demo/parameter_mappings.json', 'w') as f:
        json.dump(mimic_params, f, indent=2)
    print(f"✓ Saved parameter mappings to parameter_mappings.json")
else:
    print("⚠️  MIMIC-III data not found")

# ============================================================================
# DATASET 2: Indiana University Chest X-ray Reports
# ============================================================================
print("\n📄 DATASET 2: Indiana University Chest X-ray Reports")
print("-" * 80)

indiana_dir = Path("datasets/indiana_xray/ecgen-radiology")
if indiana_dir.exists():
    xml_files = list(indiana_dir.glob("*.xml"))
    print(f"✓ Found {len(xml_files)} XML report files")
    
    # Extract medical terminology and patterns
    medical_terms = set()
    findings_patterns = []
    
    sample_size = min(100, len(xml_files))  # Process first 100 for speed
    for xml_file in xml_files[:sample_size]:
        try:
            tree = ET.parse(xml_file)
            root = tree.getroot()
            
            # Extract findings and impressions
            for elem in root.iter():
                if elem.text and len(elem.text.strip()) > 10:
                    text = elem.text.strip().lower()
                    # Extract medical terms (words with specific patterns)
                    words = text.split()
                    for word in words:
                        if len(word) > 4 and any(c.isalpha() for c in word):
                            medical_terms.add(word)
        except:
            continue
    
    print(f"✓ Extracted {len(medical_terms)} unique medical terms")
    print(f"  Sample terms: {', '.join(list(medical_terms)[:10])}")
    
    # Save for NER training enhancement
    with open('datasets/indiana_xray/medical_terms.json', 'w') as f:
        json.dump(list(medical_terms), f, indent=2)
    print(f"✓ Saved medical terminology to medical_terms.json")
else:
    print("⚠️  Indiana X-ray data not found")

# ============================================================================
# DATASET 3: lbmaske Real-World Blood Reports (Images)
# ============================================================================
print("\n🏥 DATASET 3: lbmaske Real-World Blood Reports")
print("-" * 80)

lbmaske_dir = Path("datasets/lbmaske")
if lbmaske_dir.exists():
    image_files = list(lbmaske_dir.glob("*.png"))
    print(f"✓ Found {len(image_files)} blood report images")
    
    # Analyze file naming patterns to extract metadata
    hospitals = set()
    report_types = defaultdict(int)
    
    for img_file in image_files:
        filename = img_file.stem
        parts = filename.split('_')
        
        # Extract hospital/location code (first part)
        if len(parts) > 0:
            location = parts[0].split('-')[0]
            hospitals.add(location)
        
        # Identify report types from filename
        filename_lower = filename.lower()
        if 'lab' in filename_lower or 'report' in filename_lower:
            report_types['lab_report'] += 1
        if 'investigation' in filename_lower:
            report_types['investigation'] += 1
        if 'blood' in filename_lower:
            report_types['blood_test'] += 1
        if 'discharge' in filename_lower:
            report_types['discharge_summary'] += 1
    
    print(f"✓ Identified {len(hospitals)} hospital locations")
    print(f"  Locations: {', '.join(sorted(hospitals)[:10])}")
    print(f"✓ Report type distribution:")
    for rtype, count in sorted(report_types.items(), key=lambda x: x[1], reverse=True):
        print(f"    {rtype}: {count}")
    
    # Save metadata
    lbmaske_meta = {
        'total_images': len(image_files),
        'hospitals': list(hospitals),
        'report_types': dict(report_types),
        'sample_files': [f.name for f in image_files[:20]]
    }
    
    with open('datasets/lbmaske/metadata.json', 'w') as f:
        json.dump(lbmaske_meta, f, indent=2)
    print(f"✓ Saved metadata to metadata.json")
    
    print(f"\n💡 Note: These are image files (PNG). For OCR extraction:")
    print(f"   - Install: pip install pytesseract pillow")
    print(f"   - Or use cloud OCR: Google Vision API, AWS Textract")
else:
    print("⚠️  lbmaske data not found")

# ============================================================================
# INTEGRATION SUMMARY
# ============================================================================
print("\n" + "=" * 80)
print("📈 INTEGRATION SUMMARY")
print("=" * 80)

summary = {
    'mimic3': {
        'status': 'integrated' if mimic_lab_items.exists() else 'not_found',
        'parameters': len(lab_items_df) if mimic_lab_items.exists() else 0,
        'events': len(lab_events_df) if mimic_lab_events.exists() else 0
    },
    'indiana_xray': {
        'status': 'integrated' if indiana_dir.exists() else 'not_found',
        'reports': len(xml_files) if indiana_dir.exists() else 0,
        'terms': len(medical_terms) if indiana_dir.exists() else 0
    },
    'lbmaske': {
        'status': 'integrated' if lbmaske_dir.exists() else 'not_found',
        'images': len(image_files) if lbmaske_dir.exists() else 0,
        'hospitals': len(hospitals) if lbmaske_dir.exists() else 0
    }
}

print(f"\n✅ MIMIC-III: {summary['mimic3']['status'].upper()}")
if summary['mimic3']['status'] == 'integrated':
    print(f"   • {summary['mimic3']['parameters']} lab parameters")
    print(f"   • {summary['mimic3']['events']:,} lab events")
    print(f"   • Use for: Parameter normalization, reference ranges")

print(f"\n✅ Indiana X-ray: {summary['indiana_xray']['status'].upper()}")
if summary['indiana_xray']['status'] == 'integrated':
    print(f"   • {summary['indiana_xray']['reports']} radiology reports")
    print(f"   • {summary['indiana_xray']['terms']} medical terms")
    print(f"   • Use for: NER training, medical terminology")

print(f"\n✅ lbmaske: {summary['lbmaske']['status'].upper()}")
if summary['lbmaske']['status'] == 'integrated':
    print(f"   • {summary['lbmaske']['images']} blood report images")
    print(f"   • {summary['lbmaske']['hospitals']} hospital locations")
    print(f"   • Use for: Real-world format validation, OCR training")

# Save integration summary
with open('datasets/integration_summary.json', 'w') as f:
    json.dump(summary, f, indent=2)

print(f"\n💾 Integration summary saved to datasets/integration_summary.json")
print(f"\n🎯 NEXT STEPS:")
print(f"   1. Enhanced normalizer with MIMIC-III parameter mappings")
print(f"   2. Improved NER model with Indiana medical terminology")
print(f"   3. OCR pipeline for lbmaske image extraction")
print(f"   4. Updated evaluation with real-world data")
print("=" * 80)
