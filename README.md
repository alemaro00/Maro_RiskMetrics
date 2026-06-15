Puoi importare le tue funzioni in qualsiasi altro script Python seguendo questo pattern ma ricorda di copiare la cartella risk_lib dentro il progetto nuovo:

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

import sys
import os

# Saliamo di TRE livelli per arrivare alla radice del progetto
project_root = os.path.abspath(os.path.join(os.getcwd(), '../../../'))

if project_root not in sys.path:
    sys.path.append(project_root)

# DEBUG: stampiamo il percorso per essere sicuri al 100%
print(f"Percorso radice aggiunto: {project_root}")

# Ora importa il modulo
from risk_lib.metrics import compute_all_metrics, get_log_returns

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