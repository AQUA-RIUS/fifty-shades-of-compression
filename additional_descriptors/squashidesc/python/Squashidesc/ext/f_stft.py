"""
Computation of the Short-Time Fourier Transform (STFT) of a signal, used
by fp_cncl_filter.py to estimate the spectral envelope correction
between two signals.

The source of the ported algorithm is the Matlab library "farou".
Source functions: ``farou.stft.f_stft``, ``farou.stft.f_getStftData``,  etc.

The original Matlab code of "farou" is not redistributed with
Squashidesc; please contact its author if access to it is needed.

Only the subset of options actually used by Squashidesc is implemented,
based on fp_cncl_filter.m, which only sets ``win_size_msec``,
``hop_size_msec``, and ``padd_flag = 0`` (no border 0-padding):

  - window: 'hann', options {'periodic', 'norm1'} (the actual farou
    defaults, see f_getStftData.m / f_getWindData.m) - note: the window
    amplitude/normalization ('norm1') does not actually matter numerically
    here, since fp_cncl_filter re-normalizes each STFT frame by its own L2
    norm right after: any constant window scale factor cancels out (see
    comment below and in fp_cncl_filter.py).
  - dft_size: NOT equal to win_size! Per farou.stft.f_getStftData, the
    default (when not explicitly set, which is the case here) is
    ``2^nextpow2(2*win_size)``, i.e. the per-frame FFT is zero-padded to
    (at least) twice the window size, rounded up to a power of 2.
  - padd_flag = 0: no 0-padding at the start of the signal (frames start
    immediately at sample 0), but the signal IS zero-padded at the *end* so
    that an integer number of frames (spaced by hop_size, buffer()-style)
    fits exactly - see farou.divers.f_prepare0Padding, case 0.
  - bi_flag_b = True (default): bilateral (two-sided) spectrum, i.e. the
    STFT output keeps all ``dft_size`` frequency bins, not just the
    non-negative half.

Note: farou.stft.f_stft additionally applies a "circular shift" of each
windowed frame before the FFT (zero-phase windowing, to center the time
reference of each frame at t=0 for correct re-synthesis phase). This is a
pure circular (cyclic) shift of a zero-padded sequence, which is
mathematically a linear phase rotation in the frequency domain and thus
does NOT change the magnitude spectrum |X_m|. Since fp_cncl_filter.m only
ever uses magnitudes (``abs(Xn_m)``, ``db(Xn_m)``), this circular shift is
intentionally NOT reproduced here (same |X_m| with or without it).

Matlab author: Rémi Mignot, (Aalto University, 2013-2014; IRCAM, 2015, 2021).
Translation to Python: Claude Sonnet 5,
    with the supervision of Rémi Mignot, IRCAM, 2026.
"""

from dataclasses import dataclass
from scipy import signal as scp_sig
import numpy as np


@dataclass
class StftData:
    win_size_spl: int
    hop_size_spl: int
    dft_size: int


def f_getstftdata(win_size_msec: float, hop_size_msec: float, sr_hz: float) -> StftData:
    """
    Convert window/hop sizes from milliseconds to samples (equivalent of the
    relevant part of ``F_convSplSize``), and compute the default DFT size
    (equivalent of ``farou.stft.f_getStftData``'s ``def_dft_size``):
    ``2^nextpow2(2*win_size)``.
    """
    win_size_spl = int(np.floor(win_size_msec * sr_hz / 1000))
    hop_size_spl = int(np.floor(hop_size_msec * sr_hz / 1000))
    dft_size = 1 << int(np.ceil(np.log2(2 * win_size_spl)))
    return StftData(win_size_spl=win_size_spl, hop_size_spl=hop_size_spl, dft_size=dft_size)


def f_stft(x_v: np.ndarray, data_s: StftData) -> np.ndarray:
    """
    X_m = f_stft(x_v, data_s)

    Bilateral (two-sided) complex STFT of x_v, shape (dft_size, n_frames),
    with a periodic Hann analysis window, zero-padded (in frequency) to
    ``dft_size`` bins per frame, matching the ``padd_flag = 0`` (no
    border padding) convention of the original Matlab code (see module
    docstring for details and the restrictions that apply).
    """
    x_v = np.asarray(x_v, dtype=np.float64).ravel()
    N = data_s.win_size_spl
    H = data_s.hop_size_spl
    M = data_s.dft_size
    n_samples = x_v.shape[0]

    # Number of frames and end-padding, matching
    # farou.divers.f_prepare0Padding (padd_flag = 0: no prepend, and
    # append_size computed to make the signal length fully compatible with
    # framing via buffer()-like slicing).
    n_frames = int(np.ceil((n_samples + H - N) / H))
    n_samples_out = N + H * (n_frames - 1)
    append_size = n_samples_out - n_samples

    if append_size > 0:
        x_v = np.concatenate([x_v, np.zeros(append_size)])
    elif append_size < 0:
        x_v = x_v[:append_size]

    # Periodic Hann analysis window (farou default options: {'periodic',
    # 'norm1'} - the L1 normalization is omitted here, see module
    # docstring: it has no effect on the final result).
    window = scp_sig.windows.hann(N, sym=False)

    X_m = np.empty((M, n_frames), dtype=np.complex128)
    for i in range(n_frames):
        start = i * H
        frame = x_v[start : start + N] * window
        X_m[:, i] = np.fft.fft(frame, n=M)

    return X_m

