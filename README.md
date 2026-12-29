## Esempio rapido con 6AQQ.DE

Dalla radice del progetto usa `uv sync --locked` per installare le dipendenze.
In VS Code apri `maro_metrics/risk_lib/metrics.py` e premi **Run Python File**
con l'interprete `.venv`. L'esempio scarica l'ultimo anno di chiusure in euro
da Yahoo Finance, usa `EQQB.DE` come benchmark e stampa le metriche nel terminale.

Dalla radice del repository, puoi importare le due funzioni principali direttamente da `maro_metrics`.

Python
from maro_metrics import compute_all_metrics, get_log_returns

# 1. Prepara un DataFrame di prezzi con una colonna "Benchmark".
df_log = get_log_returns(stocks_df)

# 2. Calcola tutte le metriche in un colpo solo
# N = Trading days (es. 255)
# rf = Risk-free rate (es. 0.05 per 5%)
btstats = compute_all_metrics(df_log, N=255, rf=0.05, benchmark_col="Benchmark")

print(btstats)

============================================================================================================

maro_metrics/
├── maro_metrics/
│   ├── __init__.py      # Espone le funzioni principali
│   └── risk_lib/
│       └── metrics.py   # Calcolo delle metriche
└── pyproject.toml

============================================================================================================S

## Example of code: 
import datetime as dt
import yfinance as yf
import matplotlib.pyplot as plt
import numpy as np

from maro_metrics import compute_all_metrics, get_log_returns

# 1. Configurazione Parametri (Tutto qui!)
START_DATE = dt.datetime(2013, 1, 1)
END_DATE = dt.datetime(2020, 10, 1)
TICKERS = ['AAPL', 'AMZN', 'MSFT', 'GC=F']
BENCHMARK = '^GSPC'  # S&P 500
N = 255          # Giorni di trading
RATE = 0.05   # Risk-Free Rate (5%)

# 2. Preparazione Dati
# Scarichiamo i prezzi di chiusura
TICKERS_ALL = TICKERS + [BENCHMARK]
stocks = yf.download(TICKERS_ALL, START_DATE, END_DATE)['Close']

# --- NUOVA PARTE: Conteggio dei NaN ---
print("--- Analisi Valori Mancanti (NaN) prima della pulizia ---")
nan_per_ticker = stocks.isna().sum()
print(f"Totale complessivo di NaN nel dataset: {nan_per_ticker.sum()}\n")

stocks = stocks.dropna()  # Rimuoviamo eventuali NaN

print(stocks)  # Verifica i dati scaricati

# stocks.to_csv('stocks_data.csv')
# print("File 'stocks_data.csv' salvato con successo.")

# Convertiamo in log-returns (usando la funzione dalla tua libreria)
df = get_log_returns(stocks)

# Creiamo il portafoglio equipesato (media dei log-returns)
# Creiamo il portafoglio equipesato SOLO con le azioni (escludendo il benchmark)
df['Port'] = df[TICKERS].mean(axis=1)

print(df.head())  # Verifica i log-returns e il portafoglio

# df.to_csv('log_returns_data.csv')
# print("File 'log_returns_data.csv' salvato con successo.")

# 3. Calcolo Statistiche
# Qui passiamo RATE dal main alla funzione aggregatrice
btstats = compute_all_metrics(df, N, rf=RATE, benchmark_col=BENCHMARK)

# 4. Risultati
print("--- Statistiche di Rischio e Rendimento ---")
print(btstats)

# Visualizzazione
btstats.plot(kind='bar', subplots=True, figsize=(10, 10), title="Risk Metrics")
plt.show()

# Grafico Performance (utilizzando i log-returns cumulatati)
np.exp(df.cumsum()).plot(figsize=(10, 6), title="Performance Cumulata")
plt.show()