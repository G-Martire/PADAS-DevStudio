# padas_engine/text.py
import pandas as pd
import numpy as np


def _is_empty(value):
    return value is None or (isinstance(value, float) and np.isnan(value)) or value is pd.NA or value == ""

def TRIM(series_or_string):
    """Rimuove gli spazi iniziali e finali da una stringa o da una serie."""
    if isinstance(series_or_string, pd.Series):
        return series_or_string.apply(lambda x: x.strip() if isinstance(x, str) else x)

    if isinstance(series_or_string, str):
        return series_or_string.strip()

    return series_or_string

def TEXTJOIN(delimiter, ignore_empty, *args):
    """Unisce più valori in una singola stringa, simile a TEXTJOIN di Excel."""
    if not args:
        return ""

    if any(isinstance(arg, pd.Series) for arg in args):
        max_len = max(len(arg) if isinstance(arg, pd.Series) else 1 for arg in args)
        result = []

        for i in range(max_len):
            values = []
            for arg in args:
                if isinstance(arg, pd.Series):
                    value = arg.iloc[i] if i < len(arg) else ""
                else:
                    value = arg

                if ignore_empty and _is_empty(value):
                    continue
                values.append(str(value))

            result.append(str(delimiter).join(values))

        return pd.Series(result)

    values = []
    for arg in args:
        if ignore_empty and _is_empty(arg):
            continue
        values.append(str(arg))
    return str(delimiter).join(values)

def MID(series_or_string, start_num, length):
    """Estrae una porzione di testo da una stringa o da una serie."""
    start_idx = int(start_num) - 1
    length = int(length)

    if isinstance(series_or_string, pd.Series):
        return series_or_string.apply(lambda x: x[start_idx:start_idx + length] if isinstance(x, str) else x)

    if isinstance(series_or_string, str):
        return series_or_string[start_idx:start_idx + length]

    return series_or_string

def UPPER(series_or_string):
    """Converte il testo in maiuscolo."""
    if isinstance(series_or_string, pd.Series):
        return series_or_string.apply(lambda x: x.upper() if isinstance(x, str) else x)

    if isinstance(series_or_string, str):
        return series_or_string.upper()

    return series_or_string

def LOWER(series_or_string):
    """Converte il testo in minuscolo."""
    if isinstance(series_or_string, pd.Series):
        return series_or_string.apply(lambda x: x.lower() if isinstance(x, str) else x)

    if isinstance(series_or_string, str):
        return series_or_string.lower()

    return series_or_string# Modulo Testo (TRIM, TEXTJOIN, ecc.)
