# Squashidesc (Matlab)

Matlab version of the Squashidesc project.
This sub-module computes the *squashiness* descriptor (and others) of [[1]](#reference).

## Requirements

See [requirements.txt](requirements.txt).

Note: some dependencies may be private or local (not publicly accessible).

## Dataset and configuration

The dataset must be downloaded from Zenodo: [dataset link](https://doi.org/10.5281/zenodo.24024795).

Set the dataset path in [f_dspath.m](f_dspath.m).

## Run

Run scripts from the matlab directory (with required dependencies on the Matlab path).

- Prepare descriptors (generates data/desc.csv and data/desc.txt):

```matlab
s_preparedesc
```

- Quick test:

```matlab
s_quicktest
```

- Interactive descriptor exploration:

```matlab
s_explore
```

## Origin and Credits

- Matlab author: Remi Mignot, IRCAM, 2026.
- Project name: Squashidesc.

## Acknowledgment

This work is funded by the AQUA-RIUS project (ANR-22-CE23-0022).

## Reference

[1] D. Schwarz, R. Mignot, C. Peladeau, H. Sun, E. Demoulin, G. Peeters, H. Maaref and D. Fourer,
"Fifty Shades of Compression: Interactive Navigation in Dynamic Range Compression Plugins,"
in Proceedings of the Sound and Music Computing Conference (SMC), Zagreb, Croatia, 2026.

```bibtex
@inproceedings{schwarz2026fifty,
	author    = {Schwarz, Diemo and Mignot, R{\'e}mi and
                 Peladeau, C{\^o}me and Sun, Haoran and
                 Demoulin, {\'E}tienne and Peeters, Geoffroy and 
                 Maaref, Hichem and Fourer, Dominique},
	title     = {Fifty Shades of Compression: 
                 Interactive Navigation in Dynamic 
                 Range Compression Plugins},
	booktitle = {Proceedings of the 
                 Sound and Music Computing Conference (SMC)},
	year      = {2026},
	address   = {Zagreb, Croatia}
}
```
