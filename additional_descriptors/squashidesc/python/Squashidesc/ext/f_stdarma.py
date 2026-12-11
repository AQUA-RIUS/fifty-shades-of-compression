"""
ARMA (Prony) identification of a filter from its impulse response: fits
an autoregressive/moving-average model with a classic equation-error
technique (see e.g. Parks & Burrus, "Digital Filter Design", 1987). Used
by fp_cncl_filter.py to approximate, as an ARMA filter, the
minimum-phase spectral envelope correction estimated between x and y.

This Python code is a translation of an original Matlab code.
The translation has been performed by Claude Sonnet 5 (AI assistant),
with the supervision of the initial author.

The source of the ported algorithm is the Matlab library "farou".
Source functions: ``farou.filtid.f_stdARMA``, ``farou.filtid.f_stdAR``,
and ``farou.filtid.f_prony``.

The original Matlab code of "farou" is not redistributed with
Squashidesc; please contact its author if access to it is needed.
Only the options actually used by Squashidesc have been translated to
Python: standard AR, Prony's methods, not the full set of
methods ('shank', 'durbin', 'stmcb', 'kalman', etc.) offered by the
original functions.

Matlab author: Rémi Mignot, (Aalto University, 2013; IRCAM, 2025).
Translation to Python: Claude Sonnet 5,
    with the supervision of Rémi Mignot, IRCAM, 2026.
"""

from typing import Tuple

import numpy as np


def f_stdarma_prony(h_v: np.ndarray, nb: int, na: int) -> Tuple[np.ndarray, np.ndarray]:
    """
    b_v, a_v = f_stdarma_prony(h_v, nb, na)

    Fit an ARMA(na, nb) model b(z)/a(z) to the impulse response h_v, using
    Prony's method:

    1) Solve, in the least-squares sense, the linear prediction equations
       h[n] + sum_{k=1}^{na} a[k] h[n-k] = 0   for n = nb+1, ..., L-1
       for the denominator coefficients a[1..na] (a[0] = 1).

    2) Compute the numerator coefficients from the first nb+1 samples of
       the convolution of a with h:
       b[n] = sum_{k=0}^{min(n,na)} a[k] h[n-k]   for n = 0, ..., nb
    """
    h_v = np.asarray(h_v, dtype=np.float64).ravel()

    L = h_v.shape[0]
    min_len = nb + na + 2
    if L < min_len:
        h_v = np.concatenate([h_v, np.zeros(min_len - L)])
        L = min_len

    ns = np.arange(nb + 1, L)

    if np.all(ns - na >= 0):
        windows = np.lib.stride_tricks.sliding_window_view(h_v, na)
        A = windows[ns - na][:, ::-1]
    else:
        A = np.empty((ns.shape[0], na))
        for i, n in enumerate(ns):
            for k in range(1, na + 1):
                A[i, k - 1] = h_v[n - k]

    rhs = -h_v[ns]

    a_tail, *_ = np.linalg.lstsq(A, rhs, rcond=None)
    a_v = np.concatenate([[1.0], a_tail])

    b_v = np.zeros(nb + 1)
    for n in range(nb + 1):
        kmax = min(n, na)
        b_v[n] = np.dot(a_v[: kmax + 1], h_v[n - kmax : n + 1][::-1])

    return b_v, a_v
