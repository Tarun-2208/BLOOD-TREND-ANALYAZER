"""
Clinical Trend Analysis Engine
Time-series analysis, trend detection, and clinical flagging of blood parameters.
"""

import pandas as pd
import numpy as np
from datetime import datetime
from reference_ranges import REFERENCE_RANGES, SIGNIFICANT_CHANGES


class TrendAnalyzer:
    """Analyze blood parameter trends over time and flag clinical concerns."""

    def __init__(self):
        self.reference_ranges = REFERENCE_RANGES
        self.significant_changes = SIGNIFICANT_CHANGES

    def analyze(self, reports):
        """
        Convert list of report dicts into a time-series DataFrame.
        Input: list of {date, parameters: [{name, value, unit, ...}]}
        Output: DataFrame with columns [date, parameter, value, unit, ref_range, status]
        """
        rows = []

        for report in reports:
            report_date = report.get('date')
            
            # Skip reports without valid dates
            if report_date is None:
                print(f"⚠️ Warning: Skipping report without date: {report.get('source_file', 'unknown')}")
                continue
                
            if isinstance(report_date, str):
                try:
                    report_date = datetime.strptime(report_date, '%Y-%m-%d')
                except (ValueError, TypeError):
                    print(f"⚠️ Warning: Invalid date format '{report_date}' in {report.get('source_file', 'unknown')}")
                    continue

            for param in report.get('parameters', []):
                value = param.get('value')
                if value is None:
                    continue

                name = param.get('name', '')
                unit = param.get('unit', '')
                ref_range = param.get('ref_range', '')

                # Determine status relative to reference range
                status = self._get_status(name, value)

                rows.append({
                    'date': report_date,
                    'parameter': name,
                    'value': value,
                    'unit': unit,
                    'ref_range': ref_range,
                    'status': status,
                    'source_file': report.get('source_file', ''),
                })

        if not rows:
            return pd.DataFrame(columns=['date', 'parameter', 'value', 'unit',
                                         'ref_range', 'status', 'source_file'])

        df = pd.DataFrame(rows)
        df['date'] = pd.to_datetime(df['date'])
        df = df.sort_values(['parameter', 'date']).reset_index(drop=True)
        return df

    def _get_status(self, parameter, value):
        """Get the status of a value against reference ranges."""
        ref = self.reference_ranges.get(parameter)
        if not ref:
            return 'unknown'

        normal_low, normal_high = ref['normal']
        critical_low = ref.get('critical_low', normal_low)
        critical_high = ref.get('critical_high', normal_high)
        warning_low = ref.get('warning_low', normal_low)
        warning_high = ref.get('warning_high', normal_high)

        if value < critical_low or value > critical_high:
            return 'critical'
        elif value < warning_low or value > warning_high:
            return 'warning'
        elif value < normal_low or value > normal_high:
            return 'borderline'
        else:
            return 'normal'

    def flag_trends(self, df):
        """
        Analyze trends and flag clinically significant changes.
        Returns list of flag dicts: {parameter, severity, message, details}
        """
        flags = []

        if df.empty:
            return flags

        for param in df['parameter'].unique():
            param_df = df[df['parameter'] == param].sort_values('date')

            if len(param_df) < 2:
                # Single data point — flag if abnormal
                row = param_df.iloc[0]
                if row['status'] == 'critical':
                    flags.append({
                        'parameter': param,
                        'severity': 'alert',
                        'message': f"{self._display_name(param)} is at CRITICAL level: "
                                   f"{row['value']} {row['unit']}",
                        'details': {
                            'current_value': row['value'],
                            'status': 'critical',
                        }
                    })
                elif row['status'] == 'warning':
                    flags.append({
                        'parameter': param,
                        'severity': 'warning',
                        'message': f"{self._display_name(param)} is outside normal range: "
                                   f"{row['value']} {row['unit']}",
                        'details': {
                            'current_value': row['value'],
                            'status': 'warning',
                        }
                    })
                continue

            # ── Multi-point trend analysis ──
            values = param_df['value'].values
            dates = param_df['date'].values

            latest = values[-1]
            previous = values[-2]
            first = values[0]
            delta = latest - previous
            total_delta = latest - first

            # 1. Check latest value against reference ranges
            latest_status = param_df.iloc[-1]['status']
            latest_unit = param_df.iloc[-1]['unit']

            if latest_status == 'critical':
                flags.append({
                    'parameter': param,
                    'severity': 'alert',
                    'message': f"{self._display_name(param)} is at CRITICAL level: "
                               f"{latest} {latest_unit}",
                    'details': {
                        'current_value': latest,
                        'previous_value': previous,
                        'delta': round(delta, 2),
                        'status': 'critical',
                    }
                })

            # 2. Check for significant change between reports
            threshold = self.significant_changes.get(param)
            if threshold and abs(delta) >= threshold:
                direction = "increased" if delta > 0 else "decreased"
                sev = 'alert' if abs(delta) >= threshold * 1.5 else 'warning'
                flags.append({
                    'parameter': param,
                    'severity': sev,
                    'message': f"{self._display_name(param)} {direction} by "
                               f"{abs(round(delta, 2))} {latest_unit} "
                               f"(from {previous} to {latest})",
                    'details': {
                        'current_value': latest,
                        'previous_value': previous,
                        'delta': round(delta, 2),
                        'direction': direction,
                    }
                })

            # 3. Trend direction analysis (linear regression)
            if len(values) >= 3:
                trend_flag = self._analyze_direction(param, values, dates, latest_unit)
                if trend_flag:
                    flags.append(trend_flag)

            # 4. Consistently abnormal
            if len(values) >= 3:
                statuses = param_df['status'].values
                abnormal_count = sum(1 for s in statuses if s in ('warning', 'critical', 'borderline'))
                if abnormal_count == len(statuses):
                    flags.append({
                        'parameter': param,
                        'severity': 'warning',
                        'message': f"{self._display_name(param)} has been consistently "
                                   f"outside normal range across all {len(statuses)} reports",
                        'details': {
                            'report_count': len(statuses),
                            'all_abnormal': True,
                        }
                    })

        # Sort flags by severity (alerts first)
        severity_order = {'alert': 0, 'warning': 1}
        flags.sort(key=lambda f: severity_order.get(f['severity'], 2))

        return flags

    def _analyze_direction(self, param, values, dates, unit):
        """Analyze trend direction using linear regression slope."""
        ref = self.reference_ranges.get(param)
        if not ref:
            return None

        normal_low, normal_high = ref['normal']

        # Simple linear regression
        x = np.arange(len(values), dtype=float)
        y = np.array(values, dtype=float)

        if len(x) < 3:
            return None

        slope, intercept = np.polyfit(x, y, 1)

        # Predict next value
        next_pred = slope * (len(values)) + intercept

        # Check if trending toward abnormal
        latest = values[-1]

        # Trending high
        if slope > 0 and latest < normal_high and next_pred > normal_high:
            return {
                'parameter': param,
                'severity': 'warning',
                'message': f"{self._display_name(param)} is trending UPWARD "
                           f"({round(slope, 3)}/report) — may exceed normal range soon",
                'details': {
                    'slope': round(slope, 4),
                    'predicted_next': round(next_pred, 2),
                    'normal_high': normal_high,
                    'direction': 'increasing',
                }
            }

        # Trending low
        if slope < 0 and latest > normal_low and next_pred < normal_low:
            return {
                'parameter': param,
                'severity': 'warning',
                'message': f"{self._display_name(param)} is trending DOWNWARD "
                           f"({round(slope, 3)}/report) — may drop below normal range soon",
                'details': {
                    'slope': round(slope, 4),
                    'predicted_next': round(next_pred, 2),
                    'normal_low': normal_low,
                    'direction': 'decreasing',
                }
            }

        return None

    def _display_name(self, param):
        """Get a display-friendly name for a parameter."""
        ref = self.reference_ranges.get(param)
        if ref:
            return ref.get('description', param.replace('_', ' ').title())
        return param.replace('_', ' ').title()

    def get_summary_stats(self, df):
        """Compute summary statistics for each parameter."""
        if df.empty:
            return {}

        stats = {}
        for param in df['parameter'].unique():
            param_df = df[df['parameter'] == param].sort_values('date')
            values = param_df['value'].values
            ref = self.reference_ranges.get(param, {})

            stats[param] = {
                'display_name': self._display_name(param),
                'latest': values[-1] if len(values) > 0 else None,
                'min': round(float(np.min(values)), 2),
                'max': round(float(np.max(values)), 2),
                'mean': round(float(np.mean(values)), 2),
                'std': round(float(np.std(values)), 2) if len(values) > 1 else 0,
                'count': len(values),
                'latest_status': param_df.iloc[-1]['status'] if len(param_df) > 0 else 'unknown',
                'unit': param_df.iloc[-1]['unit'] if len(param_df) > 0 else '',
                'normal_range': ref.get('normal', (None, None)),
            }

        return stats
