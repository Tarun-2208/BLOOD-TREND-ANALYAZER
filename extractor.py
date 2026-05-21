"""
PDF Blood Report Extractor
Uses pdfplumber + regex to extract structured lab data from PDFs.
Handles 5 major report types: CBC, Thyroid, Lipid, Liver, HbA1c.
Supports table-based and key-value pair layouts.
"""

import re
import pdfplumber
from datetime import datetime


# ── Regex patterns for value extraction ─────────────────────────────

# Pattern: "Parameter Name    12.5    g/dL    13.0 - 17.0"
TABLE_ROW_PATTERN = re.compile(
    r'^(.+?)\s{2,}(\d+\.?\d*)\s+([a-zA-Z/%µ×³·\.\-]+(?:/[a-zA-Z/%µ×³·\.\-]+)?)\s+'
    r'(\d+\.?\d*\s*[-–]\s*\d+\.?\d*)?',
    re.IGNORECASE
)

# Pattern: "Parameter Name : 12.5 g/dL" or "Parameter Name - 12.5 g/dL"
KV_PATTERN = re.compile(
    r'(.+?)\s*[:\-=]\s*(\d+\.?\d*)\s*([a-zA-Z/%µ×³·\.\-]+(?:/[a-zA-Z/%µ×³·\.\-]+)?)'
    r'(?:\s*[\(\[]?\s*(\d+\.?\d*\s*[-–]\s*\d+\.?\d*)\s*[\)\]]?)?',
    re.IGNORECASE
)

# Pattern for standalone value-unit: "12.5 g/dL"
VALUE_UNIT_PATTERN = re.compile(
    r'(\d+\.?\d*)\s*([a-zA-Z/%µ×³·\.\-]+(?:/[a-zA-Z/%µ×³·\.\-]+)?)',
    re.IGNORECASE
)

# Date patterns
DATE_PATTERNS = [
    # Enhanced date patterns for better extraction
    re.compile(r'Date\s*[:\-]?\s*(\d{1,2})[/\-.](\d{1,2})[/\-.](\d{4})', re.IGNORECASE),
    re.compile(r'Report\s*Date\s*[:\-]?\s*(\d{1,2})[/\-.](\d{1,2})[/\-.](\d{4})', re.IGNORECASE),
    re.compile(r'Collection\s*Date\s*[:\-]?\s*(\d{1,2})[/\-.](\d{1,2})[/\-.](\d{4})', re.IGNORECASE),
    re.compile(r'(\d{1,2})[/\-.](\d{1,2})[/\-.](\d{4})'),  # DD/MM/YYYY or MM/DD/YYYY
    re.compile(r'(\d{4})[/\-.](\d{1,2})[/\-.](\d{1,2})'),  # YYYY/MM/DD
    re.compile(r'(\d{1,2})\s+(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\w*\s+(\d{4})', re.IGNORECASE),
    re.compile(r'(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\w*\s+(\d{1,2}),?\s+(\d{4})', re.IGNORECASE),
    re.compile(r'(\d{1,2})[/\-.](\d{1,2})[/\-.](\d{2})'),  # DD/MM/YY
]

# Month name to number mapping
MONTH_MAP = {
    'jan': 1, 'feb': 2, 'mar': 3, 'apr': 4, 'may': 5, 'jun': 6,
    'jul': 7, 'aug': 8, 'sep': 9, 'oct': 10, 'nov': 11, 'dec': 12
}

# Known parameter name patterns to help identify parameter lines
KNOWN_PARAM_PATTERNS = [
    r'h[ae]moglobin', r'hb\b', r'hgb', r'rbc', r'wbc', r'platelet', r'plt',
    r'hematocrit', r'hct', r'pcv', r'mcv', r'mch\b', r'mchc', r'rdw',
    r'neutrophil', r'lymphocyte', r'monocyte', r'eosinophil', r'basophil',
    r'esr\b', r'tsh', r't3\b', r't4\b', r'free t[34]', r'ft[34]',
    # Enhanced thyroid patterns
    r'triiodothyronine', r'thyroxine', r'total t3', r'total t4',
    r'serum t3', r'serum t4', r'free triiodothyronine', r'free thyroxine',
    r'cholesterol', r'ldl', r'hdl', r'triglyceride', r'vldl',
    r'sgot', r'sgpt', r'ast\b', r'alt\b', r'bilirubin', r'alkaline',
    r'albumin', r'globulin', r'protein', r'ggt', r'a[/:]g ratio',
    r'glucose', r'fasting', r'hba1c', r'a1c', r'blood sugar',
    r'urea', r'creatinine', r'uric acid', r'bun\b',
    r'iron', r'ferritin', r'tibc',
    r'vitamin d', r'vitamin b12', r'vit d', r'vit b12', r'folate', r'folic acid',
]


class BloodReportExtractor:
    """Extract structured lab values from blood report PDFs."""

    def __init__(self):
        self.param_patterns = [re.compile(p, re.IGNORECASE) for p in KNOWN_PARAM_PATTERNS]

    def extract_from_pdf(self, pdf_path):
        """
        Extract lab data from a PDF file.
        Returns: {
            'date': datetime or None,
            'lab_name': str,
            'source_file': str,
            'parameters': [{'name': str, 'value': float, 'unit': str, 'ref_range': str}]
        }
        """
        parameters = []
        full_text = ""
        date = None
        lab_name = ""

        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    # Try table extraction first
                    tables = page.extract_tables()
                    if tables:
                        for table in tables:
                            params = self._extract_from_table(table)
                            parameters.extend(params)

                    # Also extract from text (catches KV pairs and non-table formats)
                    text = page.extract_text() or ""
                    full_text += text + "\n"
                    text_params = self._extract_from_text(text)

                    # Merge: add text params not already found in tables
                    # Use normalized names for better deduplication
                    existing_names = set()
                    for p in parameters:
                        # Normalize: remove spaces, lowercase, keep only alphanumeric
                        normalized = re.sub(r'[^a-z0-9]', '', p['name'].lower())
                        existing_names.add(normalized)
                    
                    for tp in text_params:
                        normalized = re.sub(r'[^a-z0-9]', '', tp['name'].lower())
                        if normalized not in existing_names:
                            parameters.append(tp)
                            existing_names.add(normalized)

            # Extract date from full text
            date = self._extract_date(full_text)

            # Extract lab name (first line or header area)
            lab_name = self._extract_lab_name(full_text)

        except Exception as e:
            print(f"Error extracting from {pdf_path}: {e}")

        return {
            'date': date,
            'lab_name': lab_name,
            'source_file': pdf_path,
            'parameters': parameters,
        }

    def _extract_from_table(self, table):
        """Extract parameters from a pdfplumber table."""
        parameters = []

        if not table or len(table) < 2:
            return parameters

        # Try to identify header row
        header_idx = 0
        for i, row in enumerate(table):
            if row and any(
                cell and any(kw in str(cell).lower() for kw in ['test', 'parameter', 'investigation', 'name', 'result'])
                for cell in row if cell
            ):
                header_idx = i
                break

        # Process data rows
        for row in table[header_idx + 1:]:
            if not row or len(row) < 2:
                continue

            # Clean cells
            cells = [str(c).strip() if c else "" for c in row]
            cells = [c for c in cells if c and c != "None" and c.lower() not in ['test name', 'result', 'unit', 'bio.', 'ref.', 'interval', 'method']]
            
            if len(cells) < 2:
                continue

            # Strategy: First cell is parameter name, second is value, third is unit, fourth is ref range
            name = cells[0]
            
            # Skip if first cell looks like a header or section title
            if any(kw in name.lower() for kw in ['test name', 'parameter', 'investigation', 'result', 'unit', 'range', 'reference', 'comment', 'interpretation']):
                continue
            
            # Skip section headers (all caps, no numbers, longer than 5 chars)
            # But allow short parameter names like FT3, FT4, TSH, etc.
            if name.isupper() and len(name) > 5 and len(name.split()) <= 4 and not any(c.isdigit() for c in name):
                continue
            
            # Skip if name is just a number
            if re.match(r'^\d+\.?\d*$', name):
                continue
            
            # Skip if name doesn't match any known parameter pattern
            if not any(p.search(name) for p in self.param_patterns):
                continue
                
            value = ""
            unit = ""
            ref_range = ""

            # Look for numeric value in second cell
            if len(cells) >= 2:
                val_match = re.match(r'^(\d+\.?\d*)$', cells[1].replace(",", ""))
                if val_match:
                    value = val_match.group(1)
                    
                    # Third cell is usually unit
                    if len(cells) >= 3:
                        unit_cell = cells[2]
                        if re.match(r'^[a-zA-Z/%µ×³·\.\-]+(?:/[a-zA-Z/%µ×³·\.\-]+)?$', unit_cell):
                            unit = unit_cell
                    
                    # Fourth cell or later might be reference range
                    for j in range(3, len(cells)):
                        if re.search(r'\d+\.?\d*\s*[-–]\s*\d+\.?\d*', cells[j]):
                            ref_range = cells[j]
                            break

            # Emit parameter if we found a value
            if name and value:
                try:
                    float_val = float(value.replace(",", ""))
                    parameters.append({
                        'name': name,
                        'value': float_val,
                        'unit': unit,
                        'ref_range': ref_range,
                    })
                except ValueError:
                    pass

        return parameters

    def _extract_from_text(self, text):
        """Extract parameters from raw text using regex patterns."""
        parameters = []
        seen_names = set()

        # Enhanced pattern for TATA 1mg / Metropolis format:
        # "Hemoglobin 15.3 g/dL 13.0-17.0 Method"
        # Name Value Unit RefRange [Method]
        TATA_PATTERN = re.compile(
            r'^([A-Za-z][A-Za-z\s\-]+?)\s+(\d+\.?\d*)\s+([a-zA-Z/%µ×³·\.\-]+(?:/[a-zA-Z/%µ×³·\.\-]+)?)\s+'
            r'(\d+\.?\d*\s*[-–]\s*\d+\.?\d*)',
            re.IGNORECASE
        )

        for line in text.split('\n'):
            line = line.strip()
            if not line or len(line) < 3:
                continue

            # Skip obvious header lines
            if any(kw in line.lower() for kw in [
                'test name', 'result', 'bio. ref', 'method', 'investigation',
                'laboratory', 'hospital', 'clinic', 'doctor',
                'patient id', 'specimen', 'sample type', 'page', 'barcode',
                'collected via', 'referred by', 'report status',
            ]):
                continue

            # Skip section headers (all caps, no numbers)
            if line.isupper() and not re.search(r'\d', line):
                continue

            # Try TATA 1mg format first (most specific)
            match = TATA_PATTERN.match(line)
            if match:
                name, value, unit, ref_range = match.groups()
                name = name.strip()
                
                # Verify name looks like a parameter
                if any(p.search(name.lower()) for p in self.param_patterns):
                    normalized = re.sub(r'[^a-z0-9]', '', name.lower())
                    if normalized not in seen_names:
                        try:
                            parameters.append({
                                'name': name,
                                'value': float(value.replace(',', '')),
                                'unit': unit.strip(),
                                'ref_range': ref_range.strip(),
                            })
                            seen_names.add(normalized)
                        except ValueError:
                            pass
                continue

            # Try table-row pattern
            match = TABLE_ROW_PATTERN.match(line)
            if match:
                name, value, unit, ref_range = match.groups()
                name = name.strip()
                
                # Reject if name contains numbers (likely malformed)
                if re.search(r'\d', name):
                    continue
                    
                # Normalize for deduplication
                normalized = re.sub(r'[^a-z0-9]', '', name.lower())
                if normalized not in seen_names:
                    try:
                        parameters.append({
                            'name': name,
                            'value': float(value.replace(',', '')),
                            'unit': unit.strip(),
                            'ref_range': (ref_range or "").strip(),
                        })
                        seen_names.add(normalized)
                    except ValueError:
                        pass
                continue

            # Try key-value pattern
            match = KV_PATTERN.search(line)
            if match:
                name, value, unit, ref_range = match.groups()
                name = name.strip()
                
                # Reject if name contains numbers (likely malformed)
                if re.search(r'\d', name):
                    continue
                
                # Verify name looks like a parameter
                if any(p.search(name.lower()) for p in self.param_patterns):
                    normalized = re.sub(r'[^a-z0-9]', '', name.lower())
                    if normalized not in seen_names:
                        try:
                            parameters.append({
                                'name': name,
                                'value': float(value.replace(',', '')),
                                'unit': unit.strip(),
                                'ref_range': (ref_range or "").strip(),
                            })
                            seen_names.add(normalized)
                        except ValueError:
                            pass

        return parameters

    def _extract_date(self, text):
        """Extract the report date from text."""
        for pattern in DATE_PATTERNS:
            match = pattern.search(text)
            if match:
                groups = match.groups()
                try:
                    if len(groups) == 3:
                        g0, g1, g2 = groups

                        # Check if g0 is a month name
                        if isinstance(g0, str) and g0[:3].lower() in MONTH_MAP:
                            month = MONTH_MAP[g0[:3].lower()]
                            day = int(g1)
                            year = int(g2)
                        elif isinstance(g1, str) and g1[:3].lower() in MONTH_MAP:
                            day = int(g0)
                            month = MONTH_MAP[g1[:3].lower()]
                            year = int(g2)
                        elif int(g0) > 31:
                            # YYYY/MM/DD
                            year, month, day = int(g0), int(g1), int(g2)
                        else:
                            # DD/MM/YYYY (Indian format common)
                            day, month, year = int(g0), int(g1), int(g2)

                        # Handle 2-digit years
                        if year < 100:
                            year += 2000 if year < 50 else 1900

                        # Validate date is reasonable (not in future, not too old)
                        from datetime import datetime
                        current_year = datetime.now().year
                        if 1990 <= year <= current_year + 1:
                            return datetime(year, month, day)
                except (ValueError, TypeError):
                    continue

        return None

    def _extract_lab_name(self, text):
        """Extract lab/hospital name from the first few lines."""
        lines = text.strip().split('\n')[:5]
        for line in lines:
            line = line.strip()
            if any(kw in line.lower() for kw in ['lab', 'diagnostic', 'hospital', 'pathology', 'clinic']):
                return line
        return lines[0].strip() if lines else ""
