# pvspec2

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24982027.svg)](https://doi.org/10.5281/zenodo.24982027)

Python implementation of **PVSPEC2**, a model that estimates the spectral
mismatch factor (SMM) of photovoltaic (PV) modules from three widely available
inputs: absolute air mass, clearness index and precipitable water. PVSPEC2 is a new version of the PVSPEC model
([Pelland et al., 2020](https://doi.org/10.1109/PVSC45281.2020.9300932)).
Coefficients are provided for seven module technologies.

> **Status:** independent validation of PVSPEC2 against other spectral
> correction models is in progress. The model, its training data and its
> limitations are described in [`paper/paper.md`](paper/paper.md).

## Installation

```bash
pip install git+https://github.com/NRCan/pvspec2.git
```

or, from a clone of this repository:

```bash
pip install .
```

or, install with optional dependencies if you wish to run the unit tests

```bash
pip install ".[test]"
```


The only runtime dependency is NumPy. See `pyproject.toml` for the supported
Python versions.

## Quick start

```python
from pvspec2 import spectral_factor_pvspec2

smm = spectral_factor_pvspec2(
    airmass_absolute=1.5,
    clearness_index=0.7,
    precipitable_water=2.0,   # cm
    module_type='monosi',
)
print(smm)   # 1.0044...
```

The function works on scalars, NumPy arrays and pandas Series:

```python
import numpy as np

smm = spectral_factor_pvspec2(
    np.array([1.5, 3.0]),     # absolute air mass
    np.array([0.7, 0.4]),     # clearness index
    np.array([2.0, 1.0]),     # precipitable water, cm
    module_type='monosi',
)
# array([1.00442318, 1.02869074])
```

Multiply the SMM by the broadband irradiance reaching the cells (typically
plane-of-array irradiance) to get the effective irradiance:

```python
effective_irradiance = poa_global * smm
```

## Inputs

| Input | Description | Units | Range of the training data |
|:------|:------------|:------|:---------------------------|
| `airmass_absolute` | Absolute (pressure-adjusted) air mass | unitless | 0.83 to 5.68 |
| `clearness_index` | Global horizontal irradiance divided by extraterrestrial horizontal irradiance | unitless | 0.04 to 1.13 |
| `precipitable_water` | Atmospheric precipitable water | cm | 0.1 to 6.35 |

The [paper](paper/paper.md) explains how each input is obtained, and the
[example](examples/pvspec2_with_pvlib.py) shows how to compute them with
[pvlib python](https://pvlib-python.readthedocs.io/).

**The function does not check or clip its inputs.** Behaviour outside the
training ranges has not been tested. At night the clearness index is 
undefined, which gives infinite or NaN results, so restrict the calculation to
daytime time steps with valid inputs.

## Module types

Pass one of the following strings as `module_type` (case-insensitive):

| `module_type` | Technology |
|:--------------|:-----------|
| `monosi` | Monocrystalline silicon |
| `multisi` | Multicrystalline (polycrystalline) silicon |
| `hjt` | Silicon heterojunction |
| `asi` | Amorphous silicon |
| `cigs` | Copper indium gallium selenide (CIGS) |
| `fs4-1` | First Solar series 4-1 and earlier CdTe |
| `fs4-2` | First Solar series 4-2 and later CdTe |

The coefficients for each type are listed in the paper. To use your own
coefficients `(a1, a2, a3, a4)` instead, pass them as `coefficients` and leave
`module_type` unset. Supplying both, or neither, raises a `ValueError`.

## Example

[`examples/pvspec2_with_pvlib.py`](examples/pvspec2_with_pvlib.py) computes the
three inputs with pvlib python for a synthetic day, restricts the calculation
to valid inputs, and calculates the SMM and the effective irradiance. It needs
pvlib:

```bash
pip install -e ".[examples]"
python examples/pvspec2_with_pvlib.py
```

## Tests

```bash
pip install -e ".[test]"
python -m pytest
```

## Documentation

- [`paper/paper.md`](paper/paper.md) (and its built PDF, `paper/paper.pdf`)
  describes the model, the training data, the model selection and the
  limitations.
- The docstring of `spectral_factor_pvspec2` documents the function
  (`help(spectral_factor_pvspec2)`).

## Relation to pvlib python

The function signature and docstring follow
`pvlib.spectrum.spectral_factor_pvspec`, which implements the original PVSPEC
model, so PVSPEC2 can be used in the same way. Note that the inputs differ:
PVSPEC uses the clear-sky index, whereas PVSPEC2 uses the clearness index and
precipitable water.

## Citing

If you use this software, please cite it using the information in
[`CITATION.cff`](CITATION.cff) (GitHub shows a "Cite this repository" button).
Archived versions are available on Zenodo:
<https://doi.org/10.5281/zenodo.24982027>.

## Author

Sophie Pelland, Natural Resources Canada, CanmetENERGY (Varennes, Canada), sophie.pelland@nrcan-rncan.gc.ca.

## Licence

© His Majesty the King in Right of Canada, as represented by the Minister of Natural Resources, 2026. Licensed under the BSD-3-Clause License, see [LICENSE.md](LICENSE.md).
