"""
Enhanced NER Model Training with Integrated Datasets
Uses MIMIC-III, Indiana X-ray, and lbmaske data to improve extraction accuracy
"""
import spacy
from spacy.training import Example
from spacy.util import minibatch, compounding
import random
import json
from pathlib import Path
import pandas as pd

print("=" * 80)
print("🧠 ENHANCED NER MODEL TRAINING - INTEGRATED DATASETS")
print("=" * 80)

# ============================================================================
# STEP 1: Load Base Training Data
# ============================================================================
print("\n📚 STEP 1: Loading Base Training Data")
print("-" * 80)

training_file = Path("training_data/ner_training_data.json")
if not training_file.exists():
    print("❌ Base training data not found!")
    exit(1)

with open(training_file, 'r') as f:
    base_training_data = json.load(f)

print(f"✓ Loaded {len(base_training_data)} base training examples")

# ============================================================================
# STEP 2: Augment with MIMIC-III Parameter Mappings
# ============================================================================
print("\n📊 STEP 2: Augmenting with MIMIC-III Data")
print("-" * 80)

mimic_params_file = Path("datasets/mimic3_demo/parameter_mappings.json")
if mimic_params_file.exists():
    with open(mimic_params_file, 'r') as f:
        mimic_data = json.load(f)
    
    # Create synthetic training examples from MIMIC parameters
    mimic_examples = []
    for param in mimic_data['parameters'][:100]:  # Use first 100 parameters
        label = param['label']
        if not label or label == 'SPECIMEN TYPE':
            continue
        
        # Create training examples with common patterns
        patterns = [
            f"{label}: 12.5 mg/dL",
            f"{label} = 12.5 mg/dL",
            f"{label} 12.5 mg/dL",
            f"Test: {label}\nResult: 12.5 mg/dL",
        ]
        
        for pattern in patterns:
            # Find entity positions
            start = pattern.find(label)
            end = start + len(label)
            
            entities = [(start, end, "LAB_PARAM")]
            
            # Find value position
            val_match = pattern.find("12.5")
            if val_match != -1:
                entities.append((val_match, val_match + 4, "LAB_VALUE"))
            
            # Find unit position
            unit_match = pattern.find("mg/dL")
            if unit_match != -1:
                entities.append((unit_match, unit_match + 5, "LAB_UNIT"))
            
            mimic_examples.append((pattern, {"entities": entities}))
    
    print(f"✓ Generated {len(mimic_examples)} training examples from MIMIC-III")
    base_training_data.extend(mimic_examples)
else:
    print("⚠️  MIMIC-III parameter mappings not found")

# ============================================================================
# STEP 3: Augment with Indiana Medical Terminology
# ============================================================================
print("\n📄 STEP 3: Augmenting with Indiana Medical Terms")
print("-" * 80)

indiana_terms_file = Path("datasets/indiana_xray/medical_terms.json")
if indiana_terms_file.exists():
    with open(indiana_terms_file, 'r') as f:
        medical_terms = json.load(f)
    
    # Filter for relevant lab-related terms
    lab_related_terms = [
        term for term in medical_terms 
        if any(kw in term for kw in ['blood', 'serum', 'level', 'count', 'test', 'result'])
        and len(term) > 5 and len(term) < 30
    ]
    
    print(f"✓ Identified {len(lab_related_terms)} lab-related medical terms")
    
    # Create contextual examples
    indiana_examples = []
    for term in lab_related_terms[:50]:  # Use first 50 relevant terms
        patterns = [
            f"Laboratory {term} shows elevated levels",
            f"Patient {term} indicates normal range",
            f"The {term} was measured at 15.2 units",
        ]
        
        for pattern in patterns:
            start = pattern.find(term)
            if start != -1:
                entities = [(start, start + len(term), "LAB_PARAM")]
                indiana_examples.append((pattern, {"entities": entities}))
    
    print(f"✓ Generated {len(indiana_examples)} training examples from Indiana data")
    base_training_data.extend(indiana_examples)
else:
    print("⚠️  Indiana medical terms not found")

# ============================================================================
# STEP 4: Add Common Blood Test Patterns
# ============================================================================
print("\n🩸 STEP 4: Adding Common Blood Test Patterns")
print("-" * 80)

# Common blood parameters with variations
common_params = {
    'Hemoglobin': ['Hb', 'HGB', 'Haemoglobin', 'Hemoglobin'],
    'WBC Count': ['WBC', 'White Blood Cell', 'Leucocyte Count', 'TLC'],
    'RBC Count': ['RBC', 'Red Blood Cell', 'Erythrocyte Count'],
    'Platelet Count': ['Platelets', 'PLT', 'Thrombocyte Count'],
    'TSH': ['Thyroid Stimulating Hormone', 'TSH', 'Thyrotropin'],
    'Cholesterol': ['Total Cholesterol', 'CHOL', 'Cholesterol Total'],
    'HbA1c': ['Glycated Hemoglobin', 'HbA1c', 'A1C', 'Glycosylated Hb'],
    'Creatinine': ['Serum Creatinine', 'S. Creatinine', 'Creat'],
}

pattern_examples = []
for canonical, variations in common_params.items():
    for var in variations:
        # Multiple format patterns
        formats = [
            f"{var}: 12.5 g/dL",
            f"{var} = 12.5 g/dL (Normal: 12-16)",
            f"Test Name: {var}\nResult: 12.5\nUnit: g/dL",
            f"{var}                    12.5 g/dL",
            f"Parameter: {var}, Value: 12.5, Unit: g/dL",
        ]
        
        for fmt in formats:
            entities = []
            
            # Find parameter
            start = fmt.find(var)
            if start != -1:
                entities.append((start, start + len(var), "LAB_PARAM"))
            
            # Find value
            val_start = fmt.find("12.5")
            if val_start != -1:
                entities.append((val_start, val_start + 4, "LAB_VALUE"))
            
            # Find unit
            unit_start = fmt.find("g/dL")
            if unit_start != -1:
                entities.append((unit_start, unit_start + 4, "LAB_UNIT"))
            
            # Find reference range
            ref_start = fmt.find("12-16")
            if ref_start != -1:
                entities.append((ref_start, ref_start + 5, "REF_RANGE"))
            
            if entities:
                pattern_examples.append((fmt, {"entities": entities}))

print(f"✓ Generated {len(pattern_examples)} pattern-based examples")
base_training_data.extend(pattern_examples)

# ============================================================================
# STEP 5: Prepare Training Data
# ============================================================================
print("\n🔧 STEP 5: Preparing Training Data")
print("-" * 80)

print(f"Total training examples: {len(base_training_data)}")

# Shuffle training data
random.shuffle(base_training_data)

# Split into train/validation
split_idx = int(len(base_training_data) * 0.9)
train_data = base_training_data[:split_idx]
val_data = base_training_data[split_idx:]

print(f"✓ Training set: {len(train_data)} examples")
print(f"✓ Validation set: {len(val_data)} examples")

# ============================================================================
# STEP 6: Train Enhanced NER Model
# ============================================================================
print("\n🎯 STEP 6: Training Enhanced NER Model")
print("-" * 80)

# Load base model
nlp = spacy.blank("en")

# Create NER component
if "ner" not in nlp.pipe_names:
    ner = nlp.add_pipe("ner")
else:
    ner = nlp.get_pipe("ner")

# Add labels
labels = ["LAB_PARAM", "LAB_VALUE", "LAB_UNIT", "REF_RANGE"]
for label in labels:
    ner.add_label(label)

print(f"✓ NER component configured with labels: {labels}")

# Training configuration
n_iter = 30
dropout = 0.3
batch_size = compounding(4.0, 32.0, 1.001)

print(f"\nTraining configuration:")
print(f"  • Iterations: {n_iter}")
print(f"  • Dropout: {dropout}")
print(f"  • Batch size: dynamic (4-32)")

# Disable other pipes during training
other_pipes = [pipe for pipe in nlp.pipe_names if pipe != "ner"]
with nlp.disable_pipes(*other_pipes):
    optimizer = nlp.begin_training()
    
    print(f"\n🏋️  Training in progress...")
    print("-" * 80)
    
    for iteration in range(n_iter):
        random.shuffle(train_data)
        losses = {}
        
        # Create training examples
        examples = []
        for text, annotations in train_data:
            doc = nlp.make_doc(text)
            example = Example.from_dict(doc, annotations)
            examples.append(example)
        
        # Train in batches
        batches = minibatch(examples, size=batch_size)
        for batch in batches:
            nlp.update(batch, drop=dropout, losses=losses, sgd=optimizer)
        
        # Evaluate on validation set every 5 iterations
        if (iteration + 1) % 5 == 0:
            val_examples = []
            for text, annotations in val_data[:50]:  # Use subset for speed
                doc = nlp.make_doc(text)
                example = Example.from_dict(doc, annotations)
                val_examples.append(example)
            
            scores = nlp.evaluate(val_examples)
            print(f"Iteration {iteration + 1:2d} | Loss: {losses['ner']:.4f} | "
                  f"Precision: {scores['ents_p']:.3f} | Recall: {scores['ents_r']:.3f} | "
                  f"F1: {scores['ents_f']:.3f}")

# ============================================================================
# STEP 7: Save Enhanced Model
# ============================================================================
print("\n💾 STEP 7: Saving Enhanced Model")
print("-" * 80)

output_dir = Path("models/blood_report_ner_enhanced")
output_dir.mkdir(parents=True, exist_ok=True)

nlp.to_disk(output_dir)
print(f"✓ Model saved to {output_dir}")

# Save training metadata
metadata = {
    'total_examples': len(base_training_data),
    'train_examples': len(train_data),
    'val_examples': len(val_data),
    'iterations': n_iter,
    'labels': labels,
    'datasets_used': [
        'base_training_data',
        'mimic3_parameters',
        'indiana_medical_terms',
        'common_blood_patterns'
    ],
    'mimic3_examples': len(mimic_examples) if mimic_params_file.exists() else 0,
    'indiana_examples': len(indiana_examples) if indiana_terms_file.exists() else 0,
    'pattern_examples': len(pattern_examples),
}

with open(output_dir / 'training_metadata.json', 'w') as f:
    json.dump(metadata, f, indent=2)

print(f"✓ Training metadata saved")

# ============================================================================
# STEP 8: Test Enhanced Model
# ============================================================================
print("\n🧪 STEP 8: Testing Enhanced Model")
print("-" * 80)

test_texts = [
    "Hemoglobin: 13.5 g/dL (Normal: 12-16)",
    "TSH = 2.5 µIU/mL",
    "Total Cholesterol 180 mg/dL",
    "HbA1c: 5.8% (Reference: 4.0-5.6%)",
    "WBC Count: 7500 cells/µL",
]

print("Sample extractions:")
for text in test_texts:
    doc = nlp(text)
    print(f"\n  Text: {text}")
    if doc.ents:
        for ent in doc.ents:
            print(f"    • {ent.label_}: '{ent.text}'")
    else:
        print(f"    • No entities found")

# ============================================================================
# SUMMARY
# ============================================================================
print("\n" + "=" * 80)
print("✅ ENHANCED MODEL TRAINING COMPLETE")
print("=" * 80)

print(f"\n📊 Training Summary:")
print(f"  • Total training examples: {len(base_training_data):,}")
print(f"  • Training iterations: {n_iter}")
print(f"  • Entity types: {len(labels)}")
print(f"  • Model location: {output_dir}")

print(f"\n📈 Dataset Contributions:")
print(f"  • Base training data: {len(base_training_data) - len(mimic_examples if mimic_params_file.exists() else []) - len(indiana_examples if indiana_terms_file.exists() else []) - len(pattern_examples)}")
if mimic_params_file.exists():
    print(f"  • MIMIC-III examples: {len(mimic_examples)}")
if indiana_terms_file.exists():
    print(f"  • Indiana examples: {len(indiana_examples)}")
print(f"  • Pattern examples: {len(pattern_examples)}")

print(f"\n🎯 Next Steps:")
print(f"  1. Update extractor.py to use enhanced model")
print(f"  2. Run evaluation: python evaluate.py")
print(f"  3. Verify F1 score > 0.87")
print(f"  4. Test on real PDFs")

print("=" * 80)
