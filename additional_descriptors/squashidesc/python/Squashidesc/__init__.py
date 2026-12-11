"""
Squashidesc
============

Python port of the Matlab "Squashidesc" library (analysis of audio
compressor effects: gain prediction, descriptors of compression /
distortion, etc.).

Author: Rémi Mignot, IRCAM, 2026.

This file is part of Squashidesc module, 
supported by the AQUA-RIUS project (ANR-22-CE23-0022).
"""

from .fp_cncl_filter import ( fp_cncl_filter, FilterS )
from .fp_cncl_shft import fp_cncl_shft
from .f_COMPUTE_ALL_DESC import f_COMPUTE_ALL_DESC
from .f_SQUASHINESS import f_SQUASHINESS
from .f_cmpt_std_desc import f_cmpt_std_desc
from .f_correct import f_correct
from .f_decomp import f_decomp
from .f_compress import f_compress
from .fp_filterdesc import fp_filterdesc
from .fp_filteropt import fp_filteropt
from .fp_ircamdescriptor import fp_ircamdescriptor
