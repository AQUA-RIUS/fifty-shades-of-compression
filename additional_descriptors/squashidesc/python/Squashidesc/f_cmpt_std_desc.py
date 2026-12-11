"""
Standard descriptors computed directly on a signal:
statistics of its level in dB (median and 5/25/75/95th percentiles, plus
the inter-percentile spreads).

This Python code is a translation of the original Matlab code.
The translation has been performed by Claude Sonnet 5 (AI assistant),
with the supervision of the initial author.
Matlab source: ``matlab/lib/f_cmpt_std_desc.m``.

Matlab author: Rémi Mignot, IRCAM, 2026.
Translation to Python: Claude Sonnet 5,
    with the supervision of Rémi Mignot, IRCAM, 2026.

This file is part of Squashidesc module, 
supported by the AQUA-RIUS project (ANR-22-CE23-0022).
"""

from typing import Any, Dict, Optional
import numpy as np


# -------------------------------------------------------------------------
# Main function: 
def f_cmpt_std_desc(
    x_v: np.ndarray, sr_hz: float, desc_s: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    desc_s = f_cmpt_std_desc(x_v, sr_hz, desc_s=None)

    Compute standard descriptor.
    """
    if desc_s is None:
        desc_s = {}

    # Statistic on db(x)
    x_v    = x_v / np.sqrt(np.mean(x_v ** 2))
    x_db_v = 20 * np.log10(np.abs(x_v))

    # desc_s['xdb_mean'] = np.mean(x_db_v)
    desc_s["xdb_median"] = np.median(x_db_v)

    # Note: Matlab's prctile() uses the "method 5" (Hazen) definition of
    # percentiles; numpy's equivalent is method="hazen" (numpy's default,
    # "linear", is Matlab/R's "method 7" and gives slightly different values).
    desc_s["xdb_05pct"] = np.percentile(x_db_v,  5, method="hazen")
    desc_s["xdb_25pct"] = np.percentile(x_db_v, 25, method="hazen")
    desc_s["xdb_75pct"] = np.percentile(x_db_v, 75, method="hazen")
    desc_s["xdb_95pct"] = np.percentile(x_db_v, 95, method="hazen")

    desc_s["xdb_diff_75_25_pct"] = desc_s["xdb_75pct"] - desc_s["xdb_25pct"]
    desc_s["xdb_diff_95_05_pct"] = desc_s["xdb_95pct"] - desc_s["xdb_05pct"]


    # ----------------------------------------------------------------------------
    # Spectral descriptor
    #
    # Spectrogram (unlateral)
    # stft_param_s.win_size_msec  = 100
    # stft_param_s.hop_size_msec  = 50
    # stft_param_s.padd_flag      = 0
    # stft_param_s.bi_flag_b      = false
    # stft_param_s  = F_convSplSize( stft_param_s, sr_hz )
    # [ X_m, ~, data_s ] = farou.stft.f_stft( x_v, stft_param_s )
    # X_m = abs( X_m )
    #
    # Frequencies (Hz)
    # f_v = (0:(data_s.dft_size/2)) / data_s.dft_size * sr_hz
    #
    # Sum for normalisation
    # w_v   = sum( X_m )
    #
    # Centroid spectral
    # mu_v  = f_v * X_m ./ w_v
    #
    # Moments: order 2, 3 and 4
    # df_m  = bsxfun( @minus, f_v', mu_v )
    # m2_v  = sum( X_m .* df_m.^2  ) ./ w_v
    # m3_v  = sum( X_m .* df_m.^3  ) ./ w_v
    # m4_v  = sum( X_m .* df_m.^4  ) ./ w_v
    # sig_v = sqrt( m2_v )
    #
    # desc_s.Xmu    = mean( mu_v )
    # desc_s.Xsig   = mean( sig_v )
    # desc_s.Xskew  = mean( m3_v ./ (sig_v.^3) )
    # desc_s.Xkurt  = mean( m4_v ./ (sig_v.^4) )

    return desc_s
