import pandas as pd
import numpy as np


def IF(condition, value_if_true, value_if_false):
    """Replica la funzione IF di Google Sheets / Excel."""
    if isinstance(condition, pd.Series):
        return pd.Series(
            np.where(condition, value_if_true, value_if_false),
            index=condition.index
        )
    return value_if_true if bool(condition) else value_if_false

def IFS(*args, default=None):
    """Replica la funzione IFS evitando di annidare gli IF."""
    if len(args) % 2 != 0 and default is None:
        default = args[-1]
        args = args[:-1]
        
    conditions = args[0::2]
    choices = args[1::2]
    
    if any(isinstance(c, pd.Series) for c in conditions):
        return pd.Series(
            np.select(conditions, choices, default=default),
            index=conditions[0].index if isinstance(conditions[0], pd.Series) else None
        )
    
    for cond, choice in zip(conditions, choices):
        if bool(cond):
            return choice
    return default

def IFERROR(valore, valore_se_errore):
    """Restituisce il valore specificato se la formula valuta un errore, altrimenti il risultato della formula."""
    try:
        if isinstance(valore, str) and valore.startswith("#"):
            return valore_se_errore
        if valore is None or (isinstance(valore, float) and np.isnan(valore)):
            return valore_se_errore
        return valore
    except Exception:
        return valore_se_errore

def AND(*args):
    """Restituisce True se tutti gli argomenti sono True."""
    return all(bool(a) for a in args)

def OR(*args):
    """Restituisce True se almeno un argomento è True."""
    return any(bool(a) for a in args)

def NOT(logical):
    """Inverte il valore logico del suo argomento."""
    return not bool(logical)
