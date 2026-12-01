# padas_engine/lookup.py
import pandas as pd
import numpy as np


def XLOOKUP(lookup_value, lookup_series, return_series, if_not_found=None):
    """Replica XLOOKUP di Excel: restituisce il valore corrispondente alla chiave cercata."""
    try:
        lookup_series = pd.Series(lookup_series)
        return_series = pd.Series(return_series)
    except Exception:
        return if_not_found

    if len(lookup_series) != len(return_series):
        return if_not_found

    if isinstance(lookup_value, pd.Series):
        return pd.Series(
            [XLOOKUP(v, lookup_series, return_series, if_not_found=if_not_found) for v in lookup_value],
            index=lookup_value.index,
            dtype=object,
        )

    if lookup_value is None or (isinstance(lookup_value, (float, np.floating)) and np.isnan(lookup_value)):
        return if_not_found

    for idx, value in enumerate(lookup_series):
        try:
            if pd.isna(value):
                continue
            if value == lookup_value:
                return return_series.iloc[idx]
        except Exception:
            continue

    return if_not_found

def FILTER(dataframe, condition_series):
    """Filtra righe o elementi con una condizione booleana, in stile FILTER di Excel."""
    if isinstance(dataframe, pd.DataFrame):
        mask = pd.Series(condition_series, index=dataframe.index)
        mask = mask.fillna(False).astype(bool)
        return dataframe.loc[mask].copy()

    if isinstance(dataframe, pd.Series):
        mask = pd.Series(condition_series, index=dataframe.index)
        mask = mask.fillna(False).astype(bool)
        return dataframe.loc[mask].copy()

    return dataframe

def UNIQUE(series_or_dataframe):
    """Restituisce i valori unici preservando l'ordine di apparizione."""
    if isinstance(series_or_dataframe, pd.DataFrame):
        return series_or_dataframe.drop_duplicates().reset_index(drop=True)

    if isinstance(series_or_dataframe, pd.Series):
        try:
            return pd.Series(pd.unique(series_or_dataframe.dropna()), name=series_or_dataframe.name)
        except Exception:
            return pd.Series([], dtype="object")

    if isinstance(series_or_dataframe, (list, tuple, np.ndarray)):
        try:
            return pd.Series(pd.unique(pd.Series(series_or_dataframe).dropna()))
        except Exception:
            return pd.Series([], dtype="object")

    return [series_or_dataframe]

def SORT(dataframe, by_column, ascending=True):
    """Ordina un DataFrame o una Series in modo simile a SORT di Excel."""
    if isinstance(dataframe, pd.DataFrame):
        try:
            return dataframe.sort_values(by=by_column, ascending=ascending, na_position="last").reset_index(drop=True)
        except Exception:
            return dataframe.copy()

    if isinstance(dataframe, pd.Series):
        try:
            return dataframe.sort_values(ascending=ascending)
        except Exception:
            return dataframe.copy()

    return dataframe    # padas_engine/math_stats.py
    import pandas as pd
    import numpy as np
    
    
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
            return np.nan# Modulo Ricerca (XLOOKUP, FILTER, ecc.)
