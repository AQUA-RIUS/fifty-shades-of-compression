"""
"Squashiness" descriptors: for several smoothing time constants, predict
the compressor's gain, apply it to x to approximate y, and compute
descriptors on the residual (cosine distance between the dB-level of x
and of the predicted gain, residual energy, standard deviation of the
gain).

This Python code is a translation of the original Matlab code.
The translation has been performed by Claude Sonnet 5 (AI assistant),
with the supervision of the initial author.
Matlab source: ``matlab/lib/f_SQUASHINESS.m``.

Matlab author: Rémi Mignot, IRCAM, 2026.
Translation to Python: Claude Sonnet 5,
    with the supervision of Rémi Mignot, IRCAM, 2026.

This file is part of Squashidesc module, 
supported by the AQUA-RIUS project (ANR-22-CE23-0022).
"""

from typing import Any, Dict, Optional
import numpy as np
import Squashidesc as squash


# -------------------------------------------------------------------------
# Main function: 
def f_SQUASHINESS(
    x_v: np.ndarray, y_v: np.ndarray, sr_hz: float, desc_s: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    desc_s = f_squashiness(x_v, y_v, sr_hz, desc_s=None)

    Squashiness descriptors.
    - predict the compression gain, y = g*x,
    - apply the gain to x: xg = g*x,
    - compute the residual: r = y-xg

    Squashiness related descriptors:
    - cosine distance between: ( x_db, g_db )
    - residual energy
    - standard deviation of g.

    Remark:
    - x_v, and y_v must be corrected.
    """
    if desc_s is None:
        desc_s = {}

    # define the rms function
    def f_rms(x: np.ndarray) -> float:
        return 20 * np.log10(np.abs(np.sum(x ** 2) / np.sum(y_v ** 2)))

    # Test for some values of tau
    for tau_ms in (1, 2, 5, 10):

        # Parameters
        param_s: Dict[str, Any] = {}
        param_s["win_opt_k"] = "asym"  # 'ar'
        param_s["tau_ms"] = tau_ms
        param_s["filt_siz_ms"] = tau_ms
        param_s["filt_neg_siz_ms"] = tau_ms

        # Decompression:
        # - gain estimation
        # - and compressor cancelation
        xg_v, g_v, _ = squash.f_decomp(x_v, y_v, sr_hz, param_s)

        # Get the residual
        r_v = y_v - xg_v

        # Normalisation
        xdb_v   = 20 * np.log10(np.abs(x_v))
        gdb_v   = 20 * np.log10(np.abs(g_v))
        xn_db_v = xdb_v - np.mean(xdb_v)
        gn_db_v = gdb_v - np.mean(gdb_v)

        # Descriptors:
        cos_xg  = np.sum(xn_db_v * gn_db_v) / (np.linalg.norm(xn_db_v) * np.linalg.norm(gn_db_v))
        res_db  = f_rms(r_v)
        gdb_std = np.std(20 * np.log10(np.abs(g_v / np.mean(g_v))), ddof=1)

        # if cos_xg < 1e-5, cos_xg = 0; end
        if res_db < -200:
            res_db = -np.inf
        # if gdb_std < -200, gdb_std = -Inf; end

        desc_s[f"cos_xg_{tau_ms:02d}ms"]    = cos_xg
        desc_s[f"cos_xg_db_{tau_ms:02d}ms"] = 20 * np.log10(np.abs(cos_xg))
        desc_s[f"res_db_{tau_ms:02d}ms"]    = res_db
        desc_s[f"gdb_std_{tau_ms:02d}ms"]   = gdb_std

    return desc_s
