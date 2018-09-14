"""
type inference and validation for csv columns
"""

import re
from datetime import datetime


def infer_types(values, sample_size=100):
    """guess the data type of a column from its values"""
    if not values:
        return 'empty'

    sample = values[:sample_size]

    # check if all numeric
    numeric_count = sum(1 for v in sample if _is_numeric(v))
    if numeric_count / len(sample) > 0.9:
        # int or float?
        if all('.' not in v for v in sample if _is_numeric(v)):
            return 'integer'
        return 'float'

    # check if dates
    date_count = sum(1 for v in sample if _is_date(v))
    if date_count / len(sample) > 0.8:
        return 'date'

    # check if boolean-ish
    bool_values = {'true', 'false', 'yes', 'no', '1', '0', 't', 'f', 'y', 'n'}
    if all(v.lower() in bool_values for v in sample if v):
        return 'boolean'

    # check if email
    if all(_is_email(v) for v in sample if v):
        return 'email'

    return 'string'


def _is_numeric(val):
    try:
        float(val.replace(',', ''))
        return True
    except (ValueError, AttributeError):
        return False


def _is_date(val):
    date_patterns = [
        '%Y-%m-%d', '%m/%d/%Y', '%d/%m/%Y',
        '%Y-%m-%d %H:%M:%S', '%m/%d/%Y %H:%M',
        '%Y%m%d', '%b %d, %Y',
    ]
    for fmt in date_patterns:
        try:
            datetime.strptime(val.strip(), fmt)
            return True
        except ValueError:
            continue
    return False


def _is_email(val):
    return bool(re.match(r'^[^@]+@[^@]+\.[^@]+$', val))


def check_nulls(rows, headers):
    """check null rates for each column"""
    results = {}
    total = len(rows)
    for col in headers:
        null_count = sum(1 for row in rows if not row[col].strip())
        results[col] = {
            'null_count': null_count,
            'null_pct': null_count / total * 100 if total else 0,
        }
    return results


def find_duplicates(rows, key_columns):
    """find duplicate rows based on key columns"""
    seen = {}
    duplicates = []

    for i, row in enumerate(rows):
        key = tuple(row[c] for c in key_columns)
        if key in seen:
            duplicates.append((i, seen[key], key))
        else:
            seen[key] = i

    return duplicates
