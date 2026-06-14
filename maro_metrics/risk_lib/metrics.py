import pandas as pd
import numpy as np
import statsmodels.api as sm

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
    return model.params[1] # Il coefficiente beta

def jensen_alpha(asset_returns, benchmark_returns, rf, N):
    # Calcoliamo l'alpha annualizzato
    y = asset_returns - (rf / N)
    X = sm.add_constant(benchmark_returns - (rf / N))
    
    model = sm.OLS(y, X).fit()
    return model.params[0] * N

def compute_all_metrics(df, N, rf, benchmark_col='^GSPC'):
    # Creiamo un DataFrame pulito dove ogni colonna è allineata col benchmark
    bench = df[benchmark_col]
    stats = pd.DataFrame({
        'sharpe': df.apply(sharpe_ratio, args=(N, rf)),
        'sortino': df.apply(sortino_ratio, args=(N, rf)),
        'maxdd': df.apply(max_drawdown),
        'calmar': df.apply(calmar_ratio, args=(N, rf)),
        'alpha': df.apply(lambda x: jensen_alpha(x, bench, rf, N)),
        'beta': df.apply(lambda x: beta(x, bench))
    })
    return stats