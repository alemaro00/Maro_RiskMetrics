Puoi importare le tue funzioni in qualsiasi altro script Python seguendo questo pattern:

Python
from risk_lib.metrics import compute_all_metrics, get_log_returns

# 1. Prepara i tuoi dati (deve essere un DataFrame di prezzi)
df_log = get_log_returns(stocks_df)

# 2. Calcola tutte le metriche in un colpo solo
# N = Trading days (es. 255)
# rf = Risk-free rate (es. 0.05 per 5%)
btstats = compute_all_metrics(df_log, N=255, rf=0.05)

print(btstats)

============================================================================================================

MARO_METRICS/
├── risk_lib/
│   ├── __init__.py      # Rende 'risk_lib' un pacchetto importabile
│   └── metrics.py       # Motore di calcolo delle metriche
├── main.py              # Script di esempio
└── requirements.txt     # Dipendenze necessarie

============================================================================================================S

## Example of code: 

import datetime as dt
import yfinance as yf
import matplotlib.pyplot as plt
import numpy as np


# 1. Configurazione Parametri (Tutto qui!)
START_DATE = dt.datetime(2013, 1, 1)
END_DATE = dt.datetime(2020, 10, 1)
TICKERS = ['AAPL', 'AMZN', 'MSFT', 'GOOGL']
BENCHMARK = '^GSPC' # Non una lista
N = 255          # Giorni di trading
RATE = 0.05   # Risk-Free Rate (5%)

# 2. Preparazione Dati
# Uniamo le liste per il download
TICKERS_ALL = TICKERS + [BENCHMARK]

# Download e trasformazione
stocks = yf.download(TICKERS_ALL, START_DATE, END_DATE)['Close']

# Convertiamo in log-returns (usando la funzione dalla tua libreria)
df = get_log_returns(stocks)

# Creiamo il portafoglio equipesato (media dei log-returns)
df['Port'] = df.mean(axis=1)

# 3. Calcolo Statistiche
# Qui passiamo RATE dal main alla funzione aggregatrice
btstats = compute_all_metrics(df, N, rf=RATE benchmark_col=BENCHMARK)

# 4. Risultati
print("--- Statistiche di Rischio e Rendimento ---")
print(btstats)

# Visualizzazione
btstats.plot(kind='bar', subplots=True, figsize=(10, 10), title="Risk Metrics")
plt.show()

# Grafico Performance (utilizzando i log-returns cumulatati)
np.exp(df.cumsum()).plot(figsize=(10, 6), title="Performance Cumulata")
plt.show()

