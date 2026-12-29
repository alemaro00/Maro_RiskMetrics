# maro_metrics

Libreria Python per trasformare serie di prezzi in rendimenti logaritmici e calcolare metriche di rischio e rendimento rispetto a un benchmark.

## Avvio rapido

Dalla radice del repository, con **Python 3.14** e **uv**:

```bash
uv sync --locked
uv run --locked python maro_metrics/risk_lib/metrics.py
```

L'esempio scarica l'ultimo anno di chiusure in euro da Yahoo Finance per **6AQQ.DE** ed **EQQB.DE**. Stampa le metriche di 6AQQ.DE usando EQQB.DE come benchmark.

In VS Code, apri [metrics.py](maro_metrics/risk_lib/metrics.py), seleziona l'interprete `.venv` e premi **Run Python File**.

## Uso in uno script

```python
import pandas as pd
from maro_metrics import compute_all_metrics, get_log_returns

prezzi = pd.DataFrame({
    "Asset": [100, 102, 101, 104, 103, 105],
    "Benchmark": [100, 101, 100.5, 102, 101.4, 103],
})
rendimenti = get_log_returns(prezzi)
metriche = compute_all_metrics(rendimenti, N=252, rf=0.0, benchmark_col="Benchmark")
print(metriche)
```

Per dati reali, allinea i prezzi per data e usa la stessa valuta. `N` indica le osservazioni annue e `rf` il tasso privo di rischio annuo in forma decimale.

| Categoria | Metriche |
| --- | --- |
| Rendimento corretto per il rischio | Sharpe, Sortino, Calmar, Treynor |
| Confronto con il benchmark | Beta, alfa di Jensen |
| Rischio di perdita | Drawdown massimo, Value at Risk, Expected Shortfall |

Puoi anche importare una singola funzione, come `max_drawdown`, da `maro_metrics.risk_lib.metrics`.
