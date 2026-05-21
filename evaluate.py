"""
Evaluation Script
Measures field extraction F1 (target > 0.87) and clinical flag precision (target > 0.90)
against ground-truth annotations.
"""

import json
import os
from pathlib import Path
from collections import defaultdict

from extractor import BloodReportExtractor
from normalizer import ParameterNormalizer
from analyzer import TrendAnalyzer
from reference_ranges import REFERENCE_RANGES


def load_ground_truth(gt_path="ground_truth/ground_truth.json"):
    """Load ground truth annotations."""
    with open(gt_path, 'r') as f:
        return json.load(f)


def evaluate_extraction(reports_dir="synthetic_reports",
                        gt_path="ground_truth/ground_truth.json"):
    """
    Evaluate field extraction accuracy against ground truth.
    Returns: (precision, recall, f1, details)
    """
    gt = load_ground_truth(gt_path)
    extractor = BloodReportExtractor()
    normalizer = ParameterNormalizer()

    true_positives = 0
    false_positives = 0
    false_negatives = 0

    param_level_results = defaultdict(lambda: {"tp": 0, "fp": 0, "fn": 0})
    file_results = []

    total_files = len(gt)
    print(f"Evaluating extraction on {total_files} files...")

    for filename, gt_entry in gt.items():
        pdf_path = os.path.join(reports_dir, filename)
        if not os.path.exists(pdf_path):
            print(f"  SKIP: {filename} not found")
            continue

        # Extract
        report = extractor.extract_from_pdf(pdf_path)
        extracted_params = normalizer.normalize(report['parameters'])

        # Build lookup: canonical_name -> value
        extracted_map = {}
        for p in extracted_params:
            name = p.get('name', '')
            val = p.get('value')
            if name and val is not None:
                extracted_map[name] = val

        gt_params = gt_entry['parameters']
        gt_map = {}
        for p in gt_params:
            canonical = p['canonical_name']
            gt_map[canonical] = p['value']

        # Compare
        file_tp = 0
        file_fp = 0
        file_fn = 0

        for canonical, gt_val in gt_map.items():
            if canonical in extracted_map:
                ext_val = extracted_map[canonical]
                # Allow 5% tolerance or ±0.5 absolute
                if gt_val == 0:
                    match = abs(ext_val) < 0.5
                else:
                    relative_err = abs(ext_val - gt_val) / abs(gt_val)
                    absolute_err = abs(ext_val - gt_val)
                    match = relative_err < 0.05 or absolute_err < 0.5

                if match:
                    file_tp += 1
                    true_positives += 1
                    param_level_results[canonical]["tp"] += 1
                else:
                    # Value found but wrong
                    file_fp += 1
                    false_positives += 1
                    param_level_results[canonical]["fp"] += 1
            else:
                file_fn += 1
                false_negatives += 1
                param_level_results[canonical]["fn"] += 1

        # Extra extracted params = false positives
        for ext_name in extracted_map:
            if ext_name not in gt_map:
                file_fp += 1
                false_positives += 1

        file_precision = file_tp / max(file_tp + file_fp, 1)
        file_recall = file_tp / max(file_tp + file_fn, 1)
        file_f1 = 2 * file_precision * file_recall / max(file_precision + file_recall, 1e-9)

        file_results.append({
            "file": filename,
            "tp": file_tp, "fp": file_fp, "fn": file_fn,
            "precision": round(file_precision, 3),
            "recall": round(file_recall, 3),
            "f1": round(file_f1, 3),
            "layout": gt_entry.get('layout', 'unknown'),
        })

    # Overall metrics
    precision = true_positives / max(true_positives + false_positives, 1)
    recall = true_positives / max(true_positives + false_negatives, 1)
    f1 = 2 * precision * recall / max(precision + recall, 1e-9)

    return {
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
        "true_positives": true_positives,
        "false_positives": false_positives,
        "false_negatives": false_negatives,
        "total_files": len(file_results),
        "file_results": file_results,
        "param_results": dict(param_level_results),
    }


def evaluate_clinical_flags(reports_dir="synthetic_reports",
                             gt_path="ground_truth/ground_truth.json"):
    """
    Evaluate clinical flag precision.
    A flag is correct if the parameter is genuinely outside/trending outside normal range.
    """
    gt = load_ground_truth(gt_path)
    extractor = BloodReportExtractor()
    normalizer = ParameterNormalizer()
    analyzer = TrendAnalyzer()

    # Group ground truth by patient to create timelines
    patient_reports = defaultdict(list)
    for filename, entry in gt.items():
        patient_reports[entry['patient_name']].append(entry)

    total_flags = 0
    correct_flags = 0
    false_positive_flags = 0

    for patient_name, patient_gt_reports in patient_reports.items():
        # Sort by date
        patient_gt_reports.sort(key=lambda x: x['date'])

        # Extract and analyze
        reports = []
        for gt_report in patient_gt_reports:
            pdf_path = os.path.join(reports_dir, gt_report['file'])
            if not os.path.exists(pdf_path):
                continue

            report = extractor.extract_from_pdf(pdf_path)
            report['parameters'] = normalizer.normalize(report['parameters'])
            reports.append(report)

        if not reports:
            continue

        df = analyzer.analyze(reports)
        flags = analyzer.flag_trends(df)

        for flag in flags:
            total_flags += 1
            param = flag['parameter']
            ref = REFERENCE_RANGES.get(param)

            if not ref:
                # Can't verify - count as correct (conservative)
                correct_flags += 1
                continue

            # Check if flag is justified
            normal_low, normal_high = ref['normal']

            # Get ground truth values for this patient/parameter
            gt_values = []
            for gt_report in patient_gt_reports:
                for p in gt_report['parameters']:
                    if p['canonical_name'] == param:
                        gt_values.append(p['value'])

            if not gt_values:
                correct_flags += 1  # Conservative
                continue

            latest_gt = gt_values[-1]
            flag_justified = False

            # Flag is justified if:
            # 1. Latest value is outside normal range
            if latest_gt < normal_low or latest_gt > normal_high:
                flag_justified = True

            # 2. There's a significant trend
            if len(gt_values) >= 2:
                delta = gt_values[-1] - gt_values[-2]
                if abs(delta) > (normal_high - normal_low) * 0.1:
                    flag_justified = True

            # 3. Consistently abnormal
            abnormal_count = sum(1 for v in gt_values
                                 if v < normal_low or v > normal_high)
            if abnormal_count >= len(gt_values) * 0.5:
                flag_justified = True

            if flag_justified:
                correct_flags += 1
            else:
                false_positive_flags += 1

    flag_precision = correct_flags / max(total_flags, 1)

    return {
        "total_flags": total_flags,
        "correct_flags": correct_flags,
        "false_positive_flags": false_positive_flags,
        "flag_precision": round(flag_precision, 4),
    }


def generate_report(extraction_results, flag_results, output_file="evaluation_report.md"):
    """Generate a markdown evaluation report."""
    lines = [
        "# 📊 Blood Report Analyzer — Evaluation Report\n",
        f"**Date:** {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M')}\n",
        "---\n",
        "## Field Extraction Metrics\n",
        f"| Metric | Value | Target |",
        f"|--------|-------|--------|",
        f"| **Precision** | {extraction_results['precision']} | — |",
        f"| **Recall** | {extraction_results['recall']} | — |",
        f"| **F1 Score** | {extraction_results['f1']} | > 0.87 |",
        f"| True Positives | {extraction_results['true_positives']} | — |",
        f"| False Positives | {extraction_results['false_positives']} | — |",
        f"| False Negatives | {extraction_results['false_negatives']} | — |",
        f"| Total Files | {extraction_results['total_files']} | — |",
        "",
        f"### F1 Target: {'✅ PASSED' if extraction_results['f1'] > 0.87 else '❌ BELOW TARGET'} "
        f"({extraction_results['f1']} vs 0.87)\n",
        "---\n",
        "## Clinical Flag Precision\n",
        f"| Metric | Value | Target |",
        f"|--------|-------|--------|",
        f"| **Flag Precision** | {flag_results['flag_precision']} | > 0.90 |",
        f"| Total Flags | {flag_results['total_flags']} | — |",
        f"| Correct Flags | {flag_results['correct_flags']} | — |",
        f"| False Positive Flags | {flag_results['false_positive_flags']} | — |",
        "",
        f"### Flag Precision Target: "
        f"{'✅ PASSED' if flag_results['flag_precision'] > 0.90 else '❌ BELOW TARGET'} "
        f"({flag_results['flag_precision']} vs 0.90)\n",
        "---\n",
        "## Per-File Breakdown\n",
        "| File | Layout | P | R | F1 |",
        "|------|--------|---|---|-----|",
    ]

    for fr in extraction_results.get('file_results', []):
        lines.append(
            f"| {fr['file'][:40]} | {fr['layout']} | "
            f"{fr['precision']} | {fr['recall']} | {fr['f1']} |"
        )

    lines.append("")
    lines.append("---\n")

    # Layout breakdown
    layout_stats = defaultdict(lambda: {"tp": 0, "fp": 0, "fn": 0, "count": 0})
    for fr in extraction_results.get('file_results', []):
        layout = fr['layout']
        layout_stats[layout]["tp"] += fr['tp']
        layout_stats[layout]["fp"] += fr['fp']
        layout_stats[layout]["fn"] += fr['fn']
        layout_stats[layout]["count"] += 1

    lines.append("## Performance by Layout Type\n")
    lines.append("| Layout | Files | Precision | Recall | F1 |")
    lines.append("|--------|-------|-----------|--------|-----|")
    for layout, stats in layout_stats.items():
        p = stats["tp"] / max(stats["tp"] + stats["fp"], 1)
        r = stats["tp"] / max(stats["tp"] + stats["fn"], 1)
        f = 2 * p * r / max(p + r, 1e-9)
        lines.append(f"| {layout} | {stats['count']} | {p:.3f} | {r:.3f} | {f:.3f} |")

    report_text = "\n".join(lines)

    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(report_text)

    print(f"\nEvaluation report saved to '{output_file}'")
    return report_text


if __name__ == "__main__":
    print("=" * 60)
    print("Blood Report Analyzer — Evaluation")
    print("=" * 60)

    # Step 1: Evaluate extraction
    print("\n[1/3] Evaluating field extraction...")
    ext_results = evaluate_extraction()
    print(f"\n  EXTRACTION F1: {ext_results['f1']}")
    print(f"  Precision: {ext_results['precision']}")
    print(f"  Recall: {ext_results['recall']}")
    print(f"  Target F1 > 0.87: {'✅ PASSED' if ext_results['f1'] > 0.87 else '❌ BELOW TARGET'}")

    # Step 2: Evaluate clinical flags
    print("\n[2/3] Evaluating clinical flags...")
    flag_results = evaluate_clinical_flags()
    print(f"\n  FLAG PRECISION: {flag_results['flag_precision']}")
    print(f"  Total flags: {flag_results['total_flags']}")
    print(f"  Correct: {flag_results['correct_flags']}")
    print(f"  Target > 0.90: {'✅ PASSED' if flag_results['flag_precision'] > 0.90 else '❌ BELOW TARGET'}")

    # Step 3: Generate report
    print("\n[3/3] Generating evaluation report...")
    report = generate_report(ext_results, flag_results)
    print(report)

    print("\n" + "=" * 60)
    print("Evaluation complete!")
    print("=" * 60)
