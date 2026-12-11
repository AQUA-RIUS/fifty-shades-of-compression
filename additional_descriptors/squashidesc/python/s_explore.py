"""
Plot points ala catart...

Remark:
- The dataset and the descriptors must have been prepared (see
  ``s_preparedesc.py``).

Run this script from the ``python/`` directory (or with it on
``sys.path``), so that the ``Squashidesc`` package can be imported.

This Python code is a translation of the original Matlab code.
The translation has been performed by Claude Sonnet 5 (AI assistant),
with the supervision of the initial author.
Original matlab source: ``matlab/s_explore.m``.

Matlab author: Rémi Mignot, IRCAM, 2026.
Translation to Python: Claude Sonnet 5,
    with the supervision of Rémi Mignot, IRCAM, 2026.

This file is part of Squashidesc module, 
supported by the AQUA-RIUS project (ANR-22-CE23-0022).
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import matplotlib.pyplot as plt
import Squashidesc.p_util_disp as squash_udisp

# -------------------------------------------------------------------------
# Explore dataset

# << <<<<<<<<<<<<<<<<<<<<<<<<<<<<
# Parameters:

# Choose the parameter sampling:
#   'lsh': Latin Hypercube Samplking, 'swp': sweep, 'all': both.
choice_k = "all"
# 'lhs'; 'swp'; 'all';

# Choose the original sound:
# 'male-backing-vocals'; 'nylon-guitar'; 'upright-bass'; 'electric-guitar'; 'drumloop';
snd_name_k = "drumloop"

# Value to recompute the gain...
pltp_s = {"tau_ms": 10, "meth_k": "asym"}
# >> >>>>>>>>>>>>>>>>>>>>>>>>>>>>


# Extract descriptors for this sound, and plot the descriptor list...
desc_s  = squash_udisp.f_loaddesc("./data/desc.csv")[snd_name_k]
print(list(desc_s.keys()))

# Compressor name per plugnum (1-based).
comp_name_imap_d = squash_udisp.f_get_comp_name_imap_d()


# << <<<<<<<<<<<<<<<<<<<<<<<<<<<<
# Choose the descriptors for x and y:
# x_desc_name_k = 'xdb_median'
# y_desc_name_k = 'expcomp' # 'xdb_diff_95_05_pct'
# x_desc_name_k ='xdb_diff_95_05_pct' 
# x_desc_name_k = "h_rmse_db"
# y_desc_name_k = "xdb_diff_95_05_pct"  
x_desc_name_k = 'res_db_10ms'
y_desc_name_k = 'gdb_std_10ms'

# >> >>>>>>>>>>>>>>>>>>>>>>>>>>>>


# %% -------------------------------------------------------------------------
# Plot all

# Prepare the data and the figure(1)
plt_data_s  = squash_udisp.fp_prepareplot(x_desc_name_k, y_desc_name_k, desc_s, choice_k)
fig, ax     = squash_udisp.fp_prepare_fig1(x_desc_name_k, y_desc_name_k, snd_name_k)

# Plot data, compressor-wise
n_comp = int(plt_data_s.ic_v.max())
for k in range(1, n_comp + 1):
    squash_udisp.fp_plotcmppts(ax, k, plt_data_s, 20, 1, pltp_s)

# Post display, and wait for the user
print("Press Space/Enter to continue, and to focus compressor by compressor. ")
squash_udisp.fp_postpare_fig1(fig)
squash_udisp.fp_wait_advance_key(fig)


# %% ---------------------------------------------------------------------------
# Focus the data of compressor
plt.figure(1)
for k in range(1, n_comp + 1):
    print("Press Space/Enter to focus on the next compressor. ")
    h = squash_udisp.fp_plotcmppts(ax, k, plt_data_s, 120, 0.5, pltp_s, True)

    title_k = f'{snd_name_k} : Compressed samples: focus on "{comp_name_imap_d[k]}"'
    squash_udisp.fp_prepare_focus(fig, ax, title_k)
    squash_udisp.fp_wait_advance_key(fig)
    squash_udisp.fp_postpare_focus(fig, h)


# %% ---------------------------------------------------------------------------
# To focus one compressor manually, cell by cell (re-run this cell
# repeatedly, changing k, to step through compressors one at a time)...
if False: 
  k = 4
  squash_udisp.fp_postpare_focus(fig, h)
  print(k)
  h = squash_udisp.fp_plotcmppts(ax, k, plt_data_s, 120, 0.5, pltp_s, True)
  title_k = f'{snd_name_k} : Compressed samples: focus on "{comp_name_imap_d[k]}"'
  squash_udisp.fp_prepare_focus(fig, ax, title_k)
# ------------------------------------------------------------------------------
