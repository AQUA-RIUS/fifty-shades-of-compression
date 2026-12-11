"""
Cancel the time shift between x and y (found by cross-correlation) and
align their lengths.

This Python code is a translation of the original Matlab code.
The translation has been performed by Claude Sonnet 5 (AI assistant),
with the supervision of the initial author.
Matlab source: ``matlab/lib/fp_cncl_shft.m``.

Matlab author: Rémi Mignot, IRCAM, 2026.
Translation to Python: Claude Sonnet 5,
    with the supervision of Rémi Mignot, IRCAM, 2026.

This file is part of Squashidesc module, 
supported by the AQUA-RIUS project (ANR-22-CE23-0022).
"""

from typing import Optional, Tuple
from scipy import signal as scp_sig
import numpy as np


# -------------------------------------------------------------------------
# Main function
def fp_cncl_shft(
    x_v: np.ndarray,
    y_v: np.ndarray,
    maxlag_ms: float,
    sr_hz: float,
    g_v: Optional[np.ndarray] = None,
) -> Tuple[np.ndarray, np.ndarray, int, Optional[np.ndarray]]:
    """
    x_v, y_v, lag, g_v = fp_cncl_shft(x_v, y_v, maxlag_ms, sr_hz, g_v=None)

    Cancel the time shift between x and y, and adapt the length.
    g_v (if any) must be aligned with x_v.
    """
    x_v = np.asarray(x_v, dtype=np.float64).ravel()
    y_v = np.asarray(y_v, dtype=np.float64).ravel()

    g_b = g_v is not None and not np.all(np.isnan(g_v))
    if not g_b:
        g_v = None
    else:
        g_v = np.asarray(g_v, dtype=np.float64).ravel()

    maxlag_spl = int(np.ceil(maxlag_ms * sr_hz / 1000))

    # Cross correlation between x and y (same lag convention as Matlab's
    # xcorr(x_v, y_v, maxlag_spl)).
    full_corr = scp_sig.correlate(x_v, y_v, mode="full")
    lags = scp_sig.correlation_lags(x_v.shape[0], y_v.shape[0], mode="full")

    keep = (lags >= -maxlag_spl) & (lags <= maxlag_spl)
    xc_v = full_corr[keep]
    lags = lags[keep]

    # Get the maximum
    ilag = int(np.argmax(xc_v))
    lag = int(lags[ilag])

    # Shift the signal to the left (x or y according to the sign).
    if lag > 0:
        x_v = x_v[lag:]
        if g_b:
            g_v = g_v[lag:]
    else:
        y_v = y_v[-lag:]

    # Adapt the length
    if x_v.shape[0] > y_v.shape[0]:
        x_v = x_v[: y_v.shape[0]]
        if g_b:
            g_v = g_v[: y_v.shape[0]]
    else:
        y_v = y_v[: x_v.shape[0]]

    return x_v, y_v, lag, g_v
