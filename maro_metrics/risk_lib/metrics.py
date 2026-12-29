import pandas as pd
import numpy as np
import statsmodels.api as sm

try:
    from IPython.display import display
except ModuleNotFoundError as error:
    if error.name != "IPython":
        raise
    display = print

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
    # Sostituiamo i rendimenti positivi con 0 per misurare la deviazione solo dal target (0)
    downside_returns = np.minimum(0, series)
    # Calcoliamo lo scostamento quadratico medio (Root Mean Square) dei rendimenti al di sotto dello zero
    downside_deviation = np.sqrt(np.mean(downside_returns**2)) * np.sqrt(N)
    
    if downside_deviation == 0: return np.nan
    return mean / downside_deviation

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

def treynor_ratio(asset_returns, benchmark_returns, rf, N):
    # MODIFICA: Richiama la funzione beta allineata e gestisce eccezioni
    beta_value = beta(asset_returns, benchmark_returns)
    if beta_value == 0 or np.isnan(beta_value): return np.nan
    
    annualized_return = asset_returns.mean() * N - rf
    return annualized_return / beta_value

def value_at_risk(series, confidence_level=0.95):
    # MODIFICA: Utilizzo di nanpercentile per robustezza sui missing values
    var_threshold = np.nanpercentile(series, (1 - confidence_level) * 100)
    # Restituisce il rischio come valore positivo (perdita)
    return abs(var_threshold)

def expected_shortfall(series, confidence_level=0.95):
    # MODIFICA: Allineato alla soglia del VaR
    var_threshold = np.nanpercentile(series, (1 - confidence_level) * 100)
    
    # Media dei rendimenti peggiori (o uguali) al VaR
    # Usiamo il threshold nativo (negativo) per fare il filtro
    es_value = series[series <= var_threshold].mean()
    
    # Restituisce il rischio come valore positivo
    return abs(es_value)

def compute_all_metrics(df, N, rf, benchmark_col):
    if benchmark_col not in df.columns:
        raise ValueError(f"La colonna {benchmark_col} non esiste nel DataFrame!")
        
    bench = df[benchmark_col]
    assets = df.drop(columns=[benchmark_col])

    stats = pd.DataFrame({
        'sharpe': assets.apply(sharpe_ratio, args=(N, rf)),
        'sortino': assets.apply(sortino_ratio, args=(N, rf)),
        'maxdd': assets.apply(max_drawdown),
        'calmar': assets.apply(calmar_ratio, args=(N, rf)),
        'alpha': assets.apply(lambda x: jensen_alpha(x, bench, rf, N)),
        'beta': assets.apply(lambda x: beta(x, bench)),
        'treynor': assets.apply(lambda x: treynor_ratio(x, bench, rf, N)),
        'var': assets.apply(value_at_risk),
        'es': assets.apply(expected_shortfall)
    })
    return stats


def main():
    import yfinance as yf

    ticker = "6AQQ.DE"
    benchmark = "EQQB.DE"
    today = pd.Timestamp.now(tz="Europe/Berlin").normalize()
    quotes = yf.download(
        [ticker, benchmark],
        start=(today - pd.DateOffset(years=1)).date(),
        end=today.date(),
        auto_adjust=True,
        progress=False,
    )
    if quotes.empty or "Close" not in quotes:
        raise SystemExit("Yahoo Finance non ha restituito prezzi di chiusura.")

    prices = quotes["Close"].reindex(columns=[ticker, benchmark])
    amundi = prices[ticker].dropna()
    ratios = (amundi / amundi.shift()).loc["2026-11-16":"2026-11-23"]
    split = ratios[ratios.between(0.8 / 60, 1.2 / 60)]
    if not split.empty:
        # Rettifica lo split 1:60 se lo storico Yahoo lo mostra ancora come un salto.
        prices.loc[prices.index < split.index[0], ticker] /= 60

    prices = prices.dropna()
    if len(prices) < 3:
        raise SystemExit(f"Prezzi comuni insufficienti per {ticker} e {benchmark}.")

    returns = get_log_returns(prices)
    stats = compute_all_metrics(returns, N=252, rf=0.0, benchmark_col=benchmark)
    start, end = prices.index[[0, -1]]
    print(f"{ticker} | benchmark {benchmark} | prezzi in EUR")
    print(f"{start:%d/%m/%Y} – {end:%d/%m/%Y} | {len(returns)} rendimenti | rf ipotizzato 0%")
    print(stats.T.to_string(float_format="{:.4f}".format))


if __name__ == "__main__":
    main()
