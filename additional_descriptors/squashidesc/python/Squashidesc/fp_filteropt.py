"""
Smoothing filter used for the compressor gain prediction: symmetric
('smpl'), asymmetric ('asym') Hann-windowed FIR smoothing, or
autoregressive/one-pole ('ar') smoothing.

This Python code is a translation of the original Matlab code.
The translation has been performed by Claude Sonnet 5 (AI assistant),
with the supervision of the initial author.
Matlab source: ``matlab/lib/fp_filteropt.m``.

Matlab author: Rémi Mignot, IRCAM, 2026.
Translation to Python: Claude Sonnet 5,
    with the supervision of Rémi Mignot, IRCAM, 2026.

This file is part of Squashidesc module, 
supported by the AQUA-RIUS project (ANR-22-CE23-0022).
"""

from typing import Any, Dict, Optional
import numpy as np
from scipy import signal as scp_sig
from . import ext as squash_x


# -------------------------------------------------------------------------
# Sub-Function: get the defaut arguments
def _default_params() -> Dict[str, Any]:
    return dict(
        win_opt_k="asym",  # spl, asym, ar
        square_b=False,
        # smpl
        filt_siz_ms=10.0,
        # asym
        filt_neg_siz_ms=10.0,
        filt_pos_siz_ms=2.0,
        # ar
        tau_ms=10.0,
    )

# -------------------------------------------------------------------------
# Main function
def fp_filteropt(x_v: np.ndarray, 
                 sr_hz: float, 
                 param_s: Optional[Dict[str, Any]] = None) -> np.ndarray:
    """
    y_v = fp_filteropt(x_v, sr_hz, param_s=None)

    Special filtering for the compressor gain prediction.
    """
    x_v = np.asarray(x_v, dtype=np.float64).ravel()

    # Set the default parameters
    param_s = squash_x.adddeffield(param_s, _default_params())

    win_opt_k = param_s["win_opt_k"]

    if win_opt_k == "smpl":
        # Symmetrical filtering
        filt_siz_ms = param_s["filt_siz_ms"]
        filt_siz_spl = int(np.floor(filt_siz_ms * sr_hz / 1000 / 2)) * 2 + 1
        B_v = squash_x.f_optwind_hann(filt_siz_spl, norm1=True, win_asym=0.0)

        if param_s["square_b"]:
            B_v = B_v ** 2
            B_v = B_v / np.sum(np.abs(B_v))

        y_v = squash_x.f_filterplus(x_v, B_v, "center", "periodic")

    elif win_opt_k == "asym":
        # Asymmetrical filtering
        def conv_spl(ms: float) -> int:
            return int(np.floor(ms * sr_hz / 1000))

        nneg = conv_spl(param_s["filt_pos_siz_ms"])
        npos = conv_spl(param_s["filt_neg_siz_ms"])
        ntot = nneg + npos + 1
        asymfac = (nneg / (ntot - 1)) * 2 - 1

        B_v = squash_x.f_optwind_hann(ntot, norm1=True, win_asym=asymfac)

        if param_s["square_b"]:
            B_v = B_v ** 2
            B_v = B_v / np.sum(np.abs(B_v))

        y_v = squash_x.f_filterplus(x_v, B_v, nneg + 1, "mirrorred")

    elif win_opt_k == "ar":
        # Autoregressive filtering
        tau_ms = param_s["tau_ms"]
        a = np.exp(-1.0 / (sr_hz * tau_ms / 1000))
        y_v = scp_sig.lfilter([1 - a], [1, -a], x_v)

    else:
        raise ValueError("unknown option")

    return y_v
