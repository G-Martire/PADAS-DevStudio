# padas_engine/math_stats.py
import pandas as pd
import numpy as np


def _flat_values(*args):
    """Estrae un iteratore piatto di valori numerici da argomenti singoli, liste, tuple o Series di Pandas."""
    valori = []
    for arg in args:
        if isinstance(arg, (pd.Series, np.ndarray, list, tuple)):
            for elem in arg:
                try:
                    if elem is not None and not pd.isna(elem):
                        valori.append(float(str(elem).replace(",", ".")))
                except (ValueError, TypeError):
                    continue
        else:
            try:
                if arg is not None and not pd.isna(arg):
                    valori.append(float(str(arg).replace(",", ".")))
            except (ValueError, TypeError):
                continue
    return valori

def SUM(*args):
    """Calcola la somma di qualsiasi combinazione di celle singole, valori e intervalli (range)."""
    valori = _flat_values(*args)
    return sum(valori) if valori else 0

def AVERAGE(*args):
    """Calcola la media di qualsiasi combinazione di celle singole, valori e intervalli (range)."""
    valori = _flat_values(*args)
    return float(np.mean(valori)) if valori else np.nan

def MAX(*args):
    """Restituisce il valore massimo tra gli argomenti forniti."""
    valori = _flat_values(*args)
    return float(np.max(valori)) if valori else 0

def MIN(*args):
    """Restituisce il valore minimo tra gli argomenti forniti."""
    valori = _flat_values(*args)
    return float(np.min(valori)) if valori else 0

def _to_series(values):
    if isinstance(values, pd.Series):
        return values
    if isinstance(values, (list, tuple, np.ndarray)):
        return pd.Series(values)
    return pd.Series([values])

def _build_mask(range_series, condition):
    values = _to_series(range_series)

    if callable(condition):
        return values.apply(condition)

    if isinstance(condition, str):
        text = str(condition).strip()
        try:
            if text.startswith(">="):
                return pd.to_numeric(values, errors="coerce") >= float(text[2:])
            if text.startswith("<="):
                return pd.to_numeric(values, errors="coerce") <= float(text[2:])
            if text.startswith(">"):
                return pd.to_numeric(values, errors="coerce") > float(text[1:])
            if text.startswith("<"):
                return pd.to_numeric(values, errors="coerce") < float(text[1:])
            if text.startswith("<>"):
                return pd.to_numeric(values, errors="coerce") != float(text[2:])
            if text.startswith("="):
                return pd.to_numeric(values, errors="coerce") == float(text[1:])
        except Exception:
            pass

        return values.astype(str).str.contains(text, case=False, na=False)

    try:
        return values == condition
    except Exception:
        return pd.Series([False] * len(values), index=values.index)

def SUMIF(range_series, condition, sum_series=None):
    """Somma i valori che soddisfano una condizione, come SUMIF di Excel."""
    values = _to_series(range_series)
    sum_values = _to_series(sum_series if sum_series is not None else range_series)

    try:
        mask = _build_mask(values, condition)
        numeric = pd.to_numeric(sum_values, errors="coerce")
        return float(numeric[mask.fillna(False)].sum())
    except Exception:
        return 0

def COUNTIF(range_series, condition):
    """Conta il numero di elementi che soddisfano una condizione."""
    values = _to_series(range_series)

    try:
        mask = _build_mask(values, condition)
        return int(mask.fillna(False).sum())
    except Exception:
        return 0

def AVERAGEIF(range_series, condition, average_series=None):
    """Calcola la media dei valori che soddisfano una condizione, come AVERAGEIF di Excel."""
    values = _to_series(range_series)
    avg_values = _to_series(average_series if average_series is not None else range_series)

    try:
        mask = _build_mask(values, condition)
        numeric = pd.to_numeric(avg_values, errors="coerce")
        selected = numeric[mask.fillna(False)]

        if selected.empty:
            return np.nan
        return float(selected.mean())
    except Exception:
        return np.nan


