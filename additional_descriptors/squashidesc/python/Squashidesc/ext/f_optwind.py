"""
Construction of (optionally asymmetric) Hann analysis windows, used by
fp_filteropt.py to build the smoothing filter applied to the
compressor's estimated gain.

This Python code is a translation of an original Matlab code.
The translation has been performed by Claude Sonnet 5 (AI assistant),
with the supervision of the initial author.

The source of the ported algorithm is the Matlab library "farou".
Source functions: ``farou.window.f_optWind``, ``farou.window.f_stdWind``,
``farou.window.f_centralPoint``, and ``farou.divers.f_windSampling``.

The original Matlab code of "farou" is not redistributed with
Squashidesc; please contact its author if access to it is needed.
Only the options actually used by Squashidesc have been translated to
Python.

The ported subset of features are:
  - window name: 'hann' only,
  - normalization: 'norm1' only (``wind_v /= sum(abs(wind_v))``),
  - sampling flag: 'symmetric' only (never 'periodic' / 'basic' / 'modified'),
  - optional asymmetry factor via 'win_asym' (a float in [-1, 1]).

Matlab author: Rémi Mignot, (Aalto University, 2013; IRCAM, 2021).
Translation to Python: Claude Sonnet 5,
    with the supervision of Rémi Mignot, IRCAM, 2026.
"""

import numpy as np


def _f_central_point_symmetric(N: int, win_asym: float) -> float:
    """Equivalent of farou.window.f_centralPoint(N, win_asym, 'symmetric'),
    returning only "fcenter" (the only output actually used downstream)."""
    # b = max position of the asymmetrical window:
    #   win_asym = [ -1 0 1 ] => b = [ 0 0.5 1 ]
    b = (1 + win_asym) / 2
    # x(i) = (i-1)/(N-1) (=b);
    fcenter = (N - 1) * b + 1
    return fcenter


def _f_wind_sampling_symmetric(N: int, win_asym: float = 0.0) -> np.ndarray:
    """Equivalent of farou.window.divers.f_windSampling(N, 'symmetric', 'win_asym', win_asym)."""
    if win_asym == 0:
        return np.arange(N) / (N - 1)

    fcenter = _f_central_point_symmetric(N, win_asym)
    c = fcenter

    # Get the sample indices before and after the center.
    i1_end = min(int(np.ceil(c - 1)), N)  # 1-based inclusive end
    i1_v = np.arange(1, i1_end + 1) if i1_end >= 1 else np.array([])

    i2_start = max(int(np.ceil(c)), 1)  # 1-based inclusive start
    i2_v = np.arange(i2_start, N + 1)

    tmp = N - c
    with np.errstate(invalid="ignore", divide="ignore"):
        x1 = (i1_v - 1) / (2 * (c - 1))  # idem periodic
        x2 = (i2_v + tmp - c) / (2 * tmp)  # periodic, but with N+1 -> N
    x_v = np.concatenate([x1, x2])
    # Force the first and last phasis to 0.
    x_v[0] = 0.0
    x_v[-1] = 0.0
    return x_v


def f_optwind_hann(N: int, norm1: bool = True, win_asym: float = 0.0) -> np.ndarray:
    """
    wind_v = f_optwind_hann(N, norm1=True, win_asym=0.0)

    Equivalent of
    ``farou.window.f_optWind('hann', N, 'norm1', 'symmetric', 'win_asym', win_asym)``
    (restricted to the subset of options actually used by Squashidesc, see
    module docstring).
    """
    x_v = _f_wind_sampling_symmetric(N, win_asym)

    # 'hann' window formula (a = 0.5): wind_v = a - (1-a)*cos(2*pi*x_v)
    wind_v = 0.5 - 0.5 * np.cos(2 * np.pi * x_v)

    # Normalization
    if norm1:
        wind_v = wind_v / np.sum(np.abs(wind_v))

    return wind_v
