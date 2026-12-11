"""
Quick test of the gain prediction of compressors: load an original sound
and a compressed (either plugin-generated or synthetically compressed)
version of it, estimate the time-varying gain applied by the compressor,
and plot the result against the ground truth (when known).

Run this script from the ``python/`` directory (or with it on
``sys.path``), so that the ``Squashidesc`` package can be imported.

This Python code is a translation of the original Matlab code.
The translation has been performed by Claude Sonnet 5 (AI assistant),
with the supervision of the initial author.
Original matlab source: ``matlab/s_quicktest.m``.

Matlab author: Rémi Mignot, IRCAM, 2026.
Translation to Python: Claude Sonnet 5,
    with the supervision of Rémi Mignot, IRCAM, 2026.

This file is part of Squashidesc module, 
supported by the AQUA-RIUS project (ANR-22-CE23-0022).
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import Squashidesc as squash
import Squashidesc.p_util_disp as squash_udisp


# %% <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
# Choose the sound:
snd_name_k = 'nylon-guitar'; # "drumloop"  # 'male-backing-vocals';
cmp_name_k = 'w1limiter'# "attractor"  # 'mine';
# 'attractor'; 'w1limiter'; 'britpressor'; 'attractor';
# 'busterse'; 'molotok';
gen_num = 44; # 61 # 52  # 61; 0; 59;
# >> >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>


# ------------------------------------------------------------------------------
# Load the original sound file...
x_v, sr_hz = squash_udisp.f_load_quicktest_original(snd_name_k)

# Load the generated sound file
if cmp_name_k != "mine":
    y_v, ggold_v = squash_udisp.f_load_quicktest_generated(snd_name_k, cmp_name_k, gen_num, sr_hz)
else:
    # My compressor for test
    noise_lvl_db = float("inf")
    y_v, ggold_v = squash_udisp.f_synth_quicktest_mine(x_v, sr_hz, noise_lvl_db)


# -----------------------------------------------------------------------------
# Correct the signals (shift...)
x_v, y_v, ggold_v, _ = squash.f_correct(x_v, y_v, sr_hz, ggold_v, False)


# -----------------------------------------------------------------------------
# Estimate the gain

# %% <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
# PARAMETERS
filt_param_s = dict(win_opt_k="asym")
# filt_param_s['win_opt_c'] = ['sqrt']
filt_param_s["square_b"] = True

# For smpl
filt_param_s["filt_siz_ms"] = 10

# For asym
filt_param_s["filt_neg_siz_ms"] = 10
filt_param_s["filt_pos_siz_ms"] = 0

# For ar
filt_param_s["tau_ms"] = 10
# >> >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>


# ------------------------------------------------------------------------------
# Decompression, and gain estimation
xg_v, g_v, _yd_v = squash.f_decomp(x_v, y_v, sr_hz, filt_param_s)


# ------------------------------------------------------------------------------
# Print the results:
squash_udisp.fp_print_sig(x_v, y_v, xg_v, g_v, ggold_v, sr_hz)


if False:
    import Squashidesc.ext.p_util_disp as squash_ext_udisp
    squash_ext_udisp.f_playsound(y_v, sr_hz)
    # squash_ext_udisp.f_playsound( xg_v, sr_hz )
    # squash_ext_udisp.f_playsound( xg_v - y_v, sr_hz )
