"""
Pre-processing of an (x, y) signal pair prior to gain estimation: DC
removal, dropping of the first (possibly unreliable) samples, correction
of x's spectral envelope onto y's, and cancellation of the time shift
between the two signals (with length alignment).

This Python code is a translation of the original Matlab code.
The translation has been performed by Claude Sonnet 5 (AI assistant),
with the supervision of the initial author.
Matlab source: ``matlab/lib/f_correct.m``.

Matlab author: Rémi Mignot, IRCAM, 2026.
Translation to Python: Claude Sonnet 5,
    with the supervision of Rémi Mignot, IRCAM, 2026.

This file is part of Squashidesc module, 
supported by the AQUA-RIUS project (ANR-22-CE23-0022).
"""

from typing import Optional, Tuple
import numpy as np
from scipy import signal as scp_sig
import Squashidesc as squash

# -------------------------------------------------------------------------
# Main function: 
def f_correct(
    x_v: np.ndarray,
    y_v: np.ndarray,
    sr_hz: float,
    g_v: Optional[np.ndarray] = None,
    dispshift_b: bool = False,
):
    """
    x_v, y_v, g_v, filter_s = f_correct(x_v, y_v, sr_hz, g_v=None, dispshift_b=False)

    Remove the first samples (because of problems sometimes) -> 50ms,
    and correct the time shift, if any.

    g_v (if any) must be aligned with x_v.
    """
    x_v = np.asarray(x_v, dtype=np.float64).ravel()
    y_v = np.asarray(y_v, dtype=np.float64).ravel()
    has_g = g_v is not None
    if has_g:
        g_v = np.asarray(g_v, dtype=np.float64).ravel()

    # Apply a DC removal
    fc = 20
    b, a = scp_sig.butter(2, fc / (sr_hz / 2), btype="high")
    y_v  = scp_sig.filtfilt(b, a, y_v)
    x_v  = scp_sig.filtfilt(b, a, x_v)

    # Remove the first samples, because at the start (sometimes)
    rmshift_ms  = 50
    rmshift_spl = int(np.floor(rmshift_ms * sr_hz / 1000))
    y_v = y_v[rmshift_spl:]
    x_v = x_v[rmshift_spl:]
    if has_g:
        g_v = g_v[rmshift_spl:]

    # Filter correction, of x_v, on y_v.
    x_v, filter_s = squash.fp_cncl_filter(x_v, y_v, sr_hz)

    # Cancel the shift
    x_v, y_v, lag, g_v = squash.fp_cncl_shft(x_v, y_v, 200, sr_hz, g_v)
    if lag != rmshift_spl and dispshift_b:
        lag_disp = lag - rmshift_spl
        print(f"\nFOUND SHIFTED: {lag_disp} (spl) ({lag_disp / sr_hz * 1000:.2f} ms)")

    return x_v, y_v, g_v, filter_s
