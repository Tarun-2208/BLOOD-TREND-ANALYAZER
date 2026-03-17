"""
spaCy Custom NER Engine for Blood Report Parameter Recognition
Entity labels: LAB_PARAM, LAB_VALUE, LAB_UNIT, REF_RANGE, DATE
"""

import re
import spacy
from pathlib import Path


class NEREngine:
    """NER-based lab parameter extraction using a trained spaCy model."""

    def __init__(self, model_path=None):
        if model_path is None:
            model_path = str(Path(__file__).parent / "models" / "blood_report_ner")

        self.model_path = model_path
        self.nlp = None
        self._load_model()

    def _load_model(self):
        """Load the trained spaCy NER model, fall back to base model."""
        try:
            if Path(self.model_path).exists():
                self.nlp = spacy.load(self.model_path)
                print(f"Loaded trained NER model from {self.model_path}")
            else:
                self.nlp = spacy.load("en_core_web_sm")
                print("Using base spaCy model (trained model not found)")
        except OSError:
            try:
                self.nlp = spacy.blank("en")
                print("Using blank spaCy model")
            except Exception as e:
                print(f"Could not load any spaCy model: {e}")
                self.nlp = None

    def extract(self, text):
        """
        Run NER on text and return structured parameter records.
        Returns: list of {name, value, unit, ref_range}
        """
        if not self.nlp or not text:
            return self._regex_fallback(text)

        doc = self.nlp(text)
        entities = [(ent.text, ent.label_) for ent in doc.ents]

        # Group entities into parameter records
        records = []
        current = {}

        for text_val, label in entities:
            if label == "LAB_PARAM":
                if current.get("name") and current.get("value"):
                    records.append(current)
                current = {"name": text_val, "value": None, "unit": "", "ref_range": ""}
            elif label == "LAB_VALUE" and current.get("name"):
                try:
                    current["value"] = float(text_val.replace(",", ""))
                except ValueError:
                    pass
            elif label == "LAB_UNIT" and current.get("name"):
                current["unit"] = text_val
            elif label == "REF_RANGE" and current.get("name"):
                current["ref_range"] = text_val

        # Don't forget last record
        if current.get("name") and current.get("value"):
            records.append(current)

        # If NER didn't find much, fall back to regex
        if len(records) < 2:
            regex_results = self._regex_fallback(text)
            # Merge: add regex results for params not found by NER
            ner_names = {r["name"].lower() for r in records}
            for rr in regex_results:
                if rr["name"].lower() not in ner_names:
                    records.append(rr)

        return records

    def _regex_fallback(self, text):
        """Regex-based extraction as fallback when NER is not available or insufficient."""
        records = []
        if not text:
            return records

        # Pattern: "ParamName    value    unit    ref_low - ref_high"
        pattern = re.compile(
            r'([A-Za-z][A-Za-z\s\(\)/\-\.]+?)\s*[:\-]?\s+'
            r'(\d+\.?\d*)\s*'
            r'([a-zA-Z/%µ×³·\.\-]+(?:/[a-zA-Z/%µ×³·\.\-]+)?)\s*'
            r'(?:[\(\[]?\s*(\d+\.?\d*\s*[-–]\s*\d+\.?\d*)\s*[\)\]]?)?',
            re.IGNORECASE
        )

        seen = set()
        for match in pattern.finditer(text):
            name = match.group(1).strip()
            value_str = match.group(2)
            unit = match.group(3).strip()
            ref_range = (match.group(4) or "").strip()

            name_lower = name.lower()
            if name_lower in seen:
                continue

            # Filter out non-parameter names
            skip_words = ['page', 'report', 'date', 'time', 'age', 'phone',
                          'sample', 'specimen', 'barcode', 'ref']
            if any(sw in name_lower for sw in skip_words):
                continue

            try:
                value = float(value_str)
                records.append({
                    "name": name,
                    "value": value,
                    "unit": unit,
                    "ref_range": ref_range,
                })
                seen.add(name_lower)
            except ValueError:
                pass

        return records

    def is_trained(self):
        """Check if a trained model is loaded."""
        return Path(self.model_path).exists() and self.nlp is not None
