"""
Correct the spectral envelope (EQ) of x onto y: estimate the transfer
function H = Y/X from their STFTs, derive its minimum-phase impulse
response, fit an ARMA (Prony) filter to it, and apply that filter to x.

This Python code is a translation of the original Matlab code.
The translation has been performed by Claude Sonnet 5 (AI assistant),
with the supervision of the initial author.
Matlab source: ``matlab/lib/fp_cncl_filter.m``.

Matlab author: Rémi Mignot, IRCAM, 2026.
Translation to Python: Claude Sonnet 5,
    with the supervision of Rémi Mignot, IRCAM, 2026.

This file is part of Squashidesc module, 
supported by the AQUA-RIUS project (ANR-22-CE23-0022).
"""

from dataclasses import dataclass
import numpy as np
from scipy import signal as scp_sig
from . import ext as squash_x

@dataclass
class FilterS:
    a_v: np.ndarray
    b_v: np.ndarray
    Habs_v: np.ndarray
    fhz_v: np.ndarray


# -------------------------------------------------------------------------
# Main function
def fp_cncl_filter(x_v: np.ndarray, y_v: np.ndarray, sr_hz: float):
    """
    xh_v, filter_s = fp_cncl_filter(x_v, y_v, sr_hz)

    Correction of the spectral envelope of x to y, to correct a possible EQ.
    """
    x_v = np.asarray(x_v, dtype=np.float64).ravel()
    y_v = np.asarray(y_v, dtype=np.float64).ravel()

    # ------------------------------------------------------------
    # Spectrogram parameters
    win_size_msec = 100
    hop_size_msec = 50
    data_s = squash_x.f_getstftdata(win_size_msec, hop_size_msec, sr_hz)

    # ------------------------------------------------------------
    # Spectrogram
    X_m = squash_x.f_stft(x_v, data_s)
    Y_m = squash_x.f_stft(y_v, data_s)
    # Rk:
    # - normally, no need to use the farou.stft, a standard spectrogram
    #   should work well.

    # Normalisation (the gain is not considered)
    # X_m / Y_m have shape (dft_size, n_frames): normalize each frame
    # (column) by its own L2 norm across frequency bins (axis=0).
    Xn_m = X_m / np.sqrt(np.mean(np.abs(X_m) ** 2, axis=0, keepdims=True))
    Yn_m = Y_m / np.sqrt(np.mean(np.abs(Y_m) ** 2, axis=0, keepdims=True))

    # Averaged spectrograms in db
    Xdb_v = np.mean(20 * np.log10(np.abs(Xn_m)), axis=1)
    Ydb_v = np.mean(20 * np.log10(np.abs(Yn_m)), axis=1)

    # ------------------------------------------------------------
    # Get the estimated transfer function H = Y/X
    Hdb_v = Ydb_v - Xdb_v
    Habs_v = 10.0 ** (Hdb_v / 20.0)

    # Get the minimal phasis impulse response.
    H_v = squash_x.f_minphi(Habs_v)
    # H_v is conjugate-symmetric by construction, so h_v is real up to
    # numerical precision; keep only the real part (like Matlab implicitly
    # does downstream when using h_v as a real impulse response).
    h_v = np.real(np.fft.ifft(H_v))

    # ARMA optimisation (Prony's method, the only one used by Squashidesc)
    b_v, a_v = squash_x.f_stdarma_prony(h_v, nb=64, na=64)

    # ------------------------------------------------------------
    # Filter x to fit its spectral envelope on y.
    xh_v = scp_sig.lfilter(b_v, a_v, x_v)

    # ------------------------------------------------------------
    # Prepare the output structure to check (optional).
    n_dft  = data_s.dft_size
    n_spec = n_dft // 2 + 1
    Habs_v = Habs_v[:n_spec]
    fhz_v  = np.arange(n_spec) / n_dft * sr_hz

    filter_s = FilterS(a_v=a_v, b_v=b_v, Habs_v=Habs_v, fhz_v=fhz_v)
    return xh_v, filter_s
