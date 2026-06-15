import pandas as pd
import numpy as np
import statsmodels.api as sm
from IPython.display import display

def get_log_returns(stocks_df):
    # Log returns: ln(P_t / P_{t-1})
    return np.log(stocks_df / stocks_df.shift(1)).dropna()

def max_drawdown(log_return_series):
    # Con i log-returns, il valore cumulato è exp(cumsum)
    comp_ret = np.exp(log_return_series.cumsum())
    peak = comp_ret.expanding(min_periods=1).max()
    dd = (comp_ret / peak) - 1
    return dd.min()

def sharpe_ratio(series, N, rf):
    # Per coerenza: il rendimento medio logaritmico annualizzato
    mean = series.mean() * N - rf
    sigma = series.std() * np.sqrt(N)
    return mean / sigma

def sortino_ratio(series, N, rf):
    mean = series.mean() * N - rf
    # La volatilità al ribasso si calcola sui rendimenti negativi
    std_neg = series[series < 0].std() * np.sqrt(N)
    return mean / std_neg

def calmar_ratio(log_return_series, N, rf):
    # Il rendimento annualizzato diviso per il valore assoluto del Max DD
    annualized_return = log_return_series.mean() * N - rf
    mdd = max_drawdown(log_return_series)
    if mdd == 0: return np.nan # Evita divisioni per zero se non c'è drawdown
    return annualized_return / abs(mdd)

def beta(asset_returns, benchmark_returns):
    # Allineiamo i dati
    y = asset_returns
    X = sm.add_constant(benchmark_returns)
    
    model = sm.OLS(y, X).fit()                # Asset
    
    # Mostra la tabella HTML solo se la colonna corrente è il Portafoglio
    if getattr(asset_returns, 'name', None) == 'Port':
        display(model.summary())
        
    return model.params.iloc[1] # Il coefficiente beta

def jensen_alpha(asset_returns, benchmark_returns, rf, N):
    # Calcoliamo l'alpha annualizzato
    y = asset_returns - (rf / N)
    X = sm.add_constant(benchmark_returns - (rf / N))
    
    model = sm.OLS(y, X).fit()

    # Mostra la tabella HTML solo se la colonna corrente è il Portafoglio
    if getattr(asset_returns, 'name', None) == 'Port':
        display(model.summary())

    return model.params.iloc[0] * N

def compute_all_metrics(df, N, rf, benchmark_col):
    # Identifichiamo il benchmark in modo dinamico
    if benchmark_col not in df.columns:
        raise ValueError(f"La colonna {benchmark_col} non esiste nel DataFrame!")
        
    bench = df[benchmark_col]
    
    # Escludiamo il benchmark dagli asset (scalabile per qualsiasi numero di ticker)
    assets = df.drop(columns=[benchmark_col])

    # Creiamo un DataFrame pulito dove ogni colonna è allineata col benchmark
    stats = pd.DataFrame({
        'sharpe': assets.apply(sharpe_ratio, args=(N, rf)),
        'sortino': assets.apply(sortino_ratio, args=(N, rf)),
        'maxdd': assets.apply(max_drawdown),
        'calmar': assets.apply(calmar_ratio, args=(N, rf)),
        'alpha': assets.apply(lambda x: jensen_alpha(x, bench, rf, N)),
        'beta': assets.apply(lambda x: beta(x, bench))
    })
    return stats