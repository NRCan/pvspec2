"""Tests for spectral_factor_pvspec2. Run from the repository root with:

    python -m pytest
"""

import numpy as np
import pytest

from pvspec2 import _COEFFICIENTS, spectral_factor_pvspec2

MODULE_TYPES = list(_COEFFICIENTS)

# (airmass_absolute, clearness_index, precipitable_water)
INPUTS = [(1.5, 0.7, 2.0), (3.0, 0.4, 1.0), (1.1, 0.85, 3.5)]

# Reference values computed with the original development implementation.
REFERENCE = {
    'monosi': [1.004423176064944, 1.0286907350248677, 0.99943768906822],
    'fs4-2': [1.023099159139623, 1.0445058252011399, 1.0231599721290396],
    'asi': [1.0459655525398428, 1.0572600699139962, 1.0510897074924916],
}


@pytest.mark.parametrize('module_type', MODULE_TYPES)
def test_unit_inputs_return_first_coefficient(module_type):
    # With kt = AM = Pw = 1 every power term is 1, so M must equal a1.
    result = spectral_factor_pvspec2(1.0, 1.0, 1.0, module_type=module_type)
    assert result == pytest.approx(_COEFFICIENTS[module_type][0], rel=1e-14)


@pytest.mark.parametrize('module_type', REFERENCE)
def test_reference_values(module_type):
    for (ama, kt, pw), expected in zip(INPUTS, REFERENCE[module_type]):
        result = spectral_factor_pvspec2(ama, kt, pw, module_type=module_type)
        assert result == pytest.approx(expected, rel=1e-12)


def test_array_matches_scalar():
    ama, kt, pw = (np.array(x) for x in zip(*INPUTS))
    result = spectral_factor_pvspec2(ama, kt, pw, module_type='monosi')
    assert result.shape == (3,)
    for i, (a, k, p) in enumerate(INPUTS):
        scalar = spectral_factor_pvspec2(a, k, p, module_type='monosi')
        assert result[i] == pytest.approx(scalar, rel=1e-14)


def test_custom_coefficients_match_module_type():
    ama, kt, pw = INPUTS[0]
    by_type = spectral_factor_pvspec2(ama, kt, pw, module_type='cigs')
    by_coeff = spectral_factor_pvspec2(ama, kt, pw,
                                       coefficients=_COEFFICIENTS['cigs'])
    assert by_type == by_coeff


def test_module_type_is_case_insensitive():
    ama, kt, pw = INPUTS[0]
    assert (spectral_factor_pvspec2(ama, kt, pw, module_type='MonoSi')
            == spectral_factor_pvspec2(ama, kt, pw, module_type='monosi'))


def test_no_module_type_or_coefficients_raises():
    with pytest.raises(ValueError, match='both module_type and'):
        spectral_factor_pvspec2(1.5, 0.7, 2.0)


def test_both_module_type_and_coefficients_raises():
    with pytest.raises(ValueError, match='only one of'):
        spectral_factor_pvspec2(1.5, 0.7, 2.0, module_type='monosi',
                                coefficients=(1, 0, 0, 0))


def test_unknown_module_type_raises():
    with pytest.raises(ValueError, match='Unknown module_type'):
        spectral_factor_pvspec2(1.5, 0.7, 2.0, module_type='not-a-module')
