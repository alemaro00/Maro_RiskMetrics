"""Interfaccia pubblica per il calcolo delle metriche di rischio."""

from .risk_lib.metrics import compute_all_metrics, get_log_returns

__all__ = ["compute_all_metrics", "get_log_returns"]
