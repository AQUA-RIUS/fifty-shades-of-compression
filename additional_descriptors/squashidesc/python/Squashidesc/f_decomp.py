"""
Gain estimation ("decompression"): estimate the compressor's time-varying
gain g_v from an (x, y) signal pair, assuming y_v ~= g_v * x_v, by
smoothing x*y and x*x with the same filter and taking their ratio.

This Python code is a translation of the original Matlab code.
The translation has been performed by Claude Sonnet 5 (AI assistant),
with the supervision of the initial author.
Matlab source: ``matlab/lib/f_decomp.m``.

Matlab author: Rémi Mignot, IRCAM, 2026.
Translation to Python: Claude Sonnet 5,
    with the supervision of Rémi Mignot, IRCAM, 2026.

This file is part of Squashidesc module, 
supported by the AQUA-RIUS project (ANR-22-CE23-0022).
"""

from typing import Any, Dict, Optional, Tuple
import numpy as np
import Squashidesc as squash
from . import ext as squash_x


# -------------------------------------------------------------------------
# Sub-Function: get the defaut arguments
def _default_params() -> Dict[str, Any]:
    return dict(
        win_opt_k="ar",
        square_b=True,
        # smpl
        filt_siz_ms=10.0,
        # asym
        filt_neg_siz_ms=20.0,
        filt_pos_siz_ms=0.0,
        # ar
        tau_ms=50.0,
    )

# -------------------------------------------------------------------------
# Main function
def f_decomp(
    x_v: np.ndarray, 
    y_v: np.ndarray, 
    sr_hz: float,
    param_s: Optional[Dict[str, Any]] = None
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    xg_v, g_v, yd_v = f_decomp(x_v, y_v, sr_hz, param_s=None)

    Try to cancel the compression, assuming a standard gain on x_v.
    """
    x_v = np.asarray(x_v, dtype=np.float64).ravel()
    y_v = np.asarray(y_v, dtype=np.float64).ravel()

    # Get the parameters (see below)
    param_s = squash_x.adddeffield(param_s, _default_params())

    # Gain Prediction
    xyf_v = squash.fp_filteropt(x_v * y_v, sr_hz, param_s)
    xxf_v = squash.fp_filteropt(x_v * x_v, sr_hz, param_s)
    g_v   = xyf_v / (xxf_v + 1e-13)

    # Gain application on x, to approximate the output y.
    xg_v = g_v * x_v

    # "Decompression" of y
    yd_v = y_v / g_v

    return xg_v, g_v, yd_v
