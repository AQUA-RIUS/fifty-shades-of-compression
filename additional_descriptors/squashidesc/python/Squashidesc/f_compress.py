"""
Standard dynamic-range compressor (attack/release envelope follower +
static characteristic), used as a synthetic reference compressor to
validate the gain-prediction pipeline (see s_quicktest.py, cmp_name_k =
"mine").

This Python code is a translation of the original Matlab code.
The translation has been performed by Claude Sonnet 5 (AI assistant),
with the supervision of the initial author.
Matlab source: ``matlab/lib/f_compress.m``.

Matlab author: Rémi Mignot, IRCAM, 2026.
Translation to Python: Claude Sonnet 5,
    with the supervision of Rémi Mignot, IRCAM, 2026.

This file is part of Squashidesc module, 
supported by the AQUA-RIUS project (ANR-22-CE23-0022).
"""

from typing import Any, Dict, Optional, Tuple
import numpy as np
from . import ext as squash_x

def _db2mag(db: float) -> float:
    return 10.0 ** (db / 20.0)

# -------------------------------------------------------------------------
# Sub-Function: get the defaut arguments
def _compressor_default_params() -> Dict[str, Any]:
    return dict(
        att_time_ms=100.0,
        rel_time_ms=100.0,
        thre_db=-60.0,
        ratio=1.5,
        norm_db=-20.0,
        snr_db=float("inf"),
    )

# -------------------------------------------------------------------------
# Sub-Function: Non-Linear filtering...
def _compressor_nlfilter(absx2: np.ndarray, Aa: float, Ar: float) -> np.ndarray:
    """Non-linear (attack/release switching) filtering of the energy."""
    # allocation of the buffer
    pow_x_buff = np.zeros(absx2.shape[0])

    # Loop over each sample, for the filtering
    n_samples = absx2.shape[0]
    pow_x_old = float(np.mean(absx2))
    for isample in range(n_samples):
        absx_i = absx2[isample]

        # 2 linear filtering
        pow_a = Aa * pow_x_old + (1 - Aa) * absx_i
        pow_r = Ar * pow_x_old + (1 - Ar) * absx_i

        # Switch between the filters
        if absx_i >= (pow_a + absx_i) / 2:
            pow_x = pow_a
        else:
            pow_x = pow_r

        # Store into the buffer, and update the value of pow_x_old
        pow_x_buff[isample] = pow_x
        pow_x_old = pow_x

    return pow_x_buff


# -------------------------------------------------------------------------
# Main function: 
def f_compress(
    x_v: np.ndarray, sr_hz: float, param_s: Optional[Dict[str, Any]] = None
) -> Tuple[np.ndarray, np.ndarray]:
    """
    y_v, Gout_v = f_compress(x_v, sr_hz, param_s=None)

    Standard compression (for a test).
    """
    # Get the default parameters
    param_s = squash_x.adddeffield(param_s, _compressor_default_params())

    # get the parameters
    att_time = param_s["att_time_ms"] / 1000
    rel_time = param_s["rel_time_ms"] / 1000
    thre_db  = param_s["thre_db"]
    ratio    = param_s["ratio"]
    norm_db  = param_s["norm_db"]
    snr_db   = param_s["snr_db"]

    # prepare coefficients...
    Aa    = np.exp(-1.0 / (att_time * sr_hz))
    Ar    = np.exp(-1.0 / (rel_time * sr_hz))
    alpha = 1.0 / ratio
    S     = _db2mag(thre_db)
    K     = S ** (1 - alpha)

    x_v = np.asarray(x_v, dtype=np.float64).ravel()

    # Normalisation of x to norm_db
    norm_x_in = np.sqrt(np.mean(x_v ** 2))
    gain_norm = _db2mag(norm_db) / norm_x_in
    x_v       = x_v * gain_norm

    # Instantaneous energy of the input signal
    absx2 = np.abs(x_v) ** 2

    # ----- Non-Linear Filtering ----
    pow_x_buff = _compressor_nlfilter(absx2, Aa, Ar)

    # Energy to amplitude
    amp_x_buff = pow_x_buff ** 0.5

    # Apply the characteristic -> g_y
    amp_y_buff = amp_x_buff.copy()
    mask = amp_x_buff > S
    amp_y_buff[mask] = K * amp_x_buff[mask] ** alpha
    amp_y_buff = amp_y_buff / K

    # Get the time-varying gain to apply to y
    Gcomp_v = amp_y_buff / (amp_x_buff + np.finfo(float).eps)
    y_v     = Gcomp_v * x_v

    # Renormalization
    Grenorm = 1.0 / (np.sqrt(np.mean(y_v ** 2)) * gain_norm)
    y_v     = Grenorm * y_v

    # Total gain...
    Gout_v = Gcomp_v * Grenorm * gain_norm

    # Add a noise...
    n_y    = y_v.shape[0]
    norm_y = np.sqrt(np.sum(y_v ** 2) / n_y)
    y_v    = y_v + _db2mag(-snr_db) * norm_y * np.random.randn(*y_v.shape)

    return y_v, Gout_v
