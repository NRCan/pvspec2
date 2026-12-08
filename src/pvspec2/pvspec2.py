"""
© His Majesty the King in Right of Canada, as represented by the Minister of Natural Resources, 2026. 
Licensed under the BSD 3-Clause License. See LICENSE.md in the repository root. 

PVSPEC2 spectral mismatch model.

An extension of the PVSPEC model that replaces clear-sky index with clearness index,
and adds precipitable water as an input. The function signature and docstring layout
follow ``pvlib.spectrum.spectral_factor_pvspec`` from pvlib python.
"""

import numpy as np

# Coefficients (a1, a2, a3, a4) for M = a1 * kt**a2 * AMa**a3 * Pw**a4
_COEFFICIENTS = {
    'multisi': (0.977069769935414, -0.0549087096088194, 0.00112275483608229, 0.0114791081095723),
    'monosi': (0.977441769263496, -0.0543329798168606, 0.00120025670627887, 0.0106241618175835),
    'fs4-2': (0.985556439570332, -0.0723241090445600, -0.00744316063665056, 0.0210735048406086),
    'fs4-1': (0.984404469495458, -0.0589998588474750, -0.00602006401552135, 0.0213636486718549),
    'cigs': (0.976299778273455, -0.0421134426638126, 0.00411345514394916, 0.00728871623284480),
    'asi': (1.01217765488144, -0.0738705387412094, -0.0219461151691231, 0.0221986656005533),
    'hjt': (0.974237707672232, -0.0491494364310884, 0.00464260766207460, 0.0110331913382486),
}


def spectral_factor_pvspec2(airmass_absolute, clearness_index,
                            precipitable_water, module_type=None,
                            coefficients=None):
    r"""
    Estimate a technology-specific spectral mismatch factor from absolute
    airmass, clearness index and precipitable water using the PVSPEC2 model.

    Model coefficients are derived using spectral
    irradiance and other meteorological data from eight locations. Coefficients
    for seven module types are available via the ``module_type`` parameter.
    More details on the model can be found in [1]_.

    Parameters
    ----------
    airmass_absolute : numeric
        absolute (pressure-adjusted) airmass. [unitless]

    clearness_index : numeric
        clearness index. [unitless]

    precipitable_water : numeric
        atmospheric precipitable water. [cm]

    module_type : str, optional
        One of the following PV technology strings:

        * ``'fs4-1'`` - First Solar series 4-1 and earlier CdTe module.
        * ``'fs4-2'`` - First Solar 4-2 and later CdTe module.
        * ``'monosi'`` - monocrystalline silicon module.
        * ``'multisi'`` - multicrystalline silicon module.
        * ``'cigs'`` - copper indium gallium selenide module.
        * ``'asi'`` - amorphous silicon module.
        * ``'hjt'`` - silicon heterojunction module.

    coefficients : array-like, optional
        user-defined coefficients, if not using one of the default coefficient
        sets via the ``module_type`` parameter.

    Returns
    -------
    mismatch : numeric
        spectral mismatch factor (unitless) which is multiplied
        with broadband irradiance reaching a module's cells to estimate
        effective irradiance, i.e., the irradiance that is converted to
        electrical current.

    Notes
    -----
    The PVSPEC2 model parameterises the spectral mismatch factor as a function
    of absolute air mass, clearness index and precipitable water as follows:

    .. math::

        M = a_1 kt^{a_2} AM_a^{a_3} Pw^{a_4},

    where :math:`M` is the spectral mismatch factor, :math:`kt` is the
    clearness index, :math:`AM_a` is the absolute air mass, :math:`Pw` is the
    precipitable water, and :math:`a_1, a_2, a_3, a_4` are module-specific
    coefficients. As in the PVSPEC model publication [3]_, absolute air mass
    (denoted as :math:`AM`) is estimated starting from the Kasten and Young
    relative air mass [4]_. The clearness index, which is the ratio of global
    to extraterrestrial irradiance on a horizontal plane, is estimated using
    [5]_. Precipitable water can either be input directly or estimated from
    ambient temperature and relative humidity using
    ``pvlib.atmosphere.gueymard94_pw`` ([6]_, [7]_, [8]_).

    References
    ----------
    .. [1] Pelland, S. (2026). PVSPEC2 (Version v0.1.0) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.24982028
    .. [2] Anderson, K., Hansen, C., Holmgren, W., Jensen, A., Mikofski, M., and
       Driesse, A., pvlib python: 2023 project update,
       Journal of Open Source Software, 8(92), 5994, 2023, doi: 10.21105/joss.05994.
    .. [3] Pelland, S., Beswick, C., Thevenard, D., Côté, A., Pai, A. and
       Poissant, Y., Development and testing of the PVSPEC model of
       photovoltaic spectral mismatch factor, 47th IEEE Photovoltaic
       Specialists Conference (PVSC), pp. 1258-1264, 2020,
       :doi:`10.1109/PVSC45281.2020.9300932`.
    .. [4] Kasten, F. and Young, A.T., Revised optical air mass tables
       and approximation formula, Applied Optics, 28(22), pp.4735-4738, 1989,
       :doi:`10.1364/AO.28.004735`
    .. [5] Maxwell, E. L., A Quasi-Physical Model for Converting Hourly
       Global Horizontal to Direct Normal Insolation, Technical
       Report No. SERI/TR-215-3087, Golden, CO: Solar Energy Research
       Institute, 1987.
    .. [6] W. M. Keogh and A. W. Blakers, Accurate Measurement, Using Natural
       Sunlight, of Silicon Solar Cells, Prog. in Photovoltaics: Res.
       and Appl., vol 12, pp. 1-19, 2004, :doi:`10.1002/pip.517`.
    .. [7] C. Gueymard, Analysis of Monthly Average Atmospheric Precipitable
       Water and Turbidity in Canada and Northern United States,
       Solar Energy vol 53(1), pp. 57-71, 1994.
    .. [8] C. Gueymard, Assessment of the Accuracy and Computing Speed of
       simplified saturation vapor equations using a new reference
       dataset, J. of Applied Meteorology, vol. 32(7), pp.
       1294-1300, 1993.

    """

    options = ", ".join(_COEFFICIENTS.keys())

    if module_type is not None and coefficients is None:
        try:
            coefficients = _COEFFICIENTS[module_type.lower()]
        except KeyError:
            raise ValueError(f"Unknown module_type '{module_type}'. "
                             f"module_type can be one of {options}.")
    elif module_type is None and coefficients is not None:
        pass
    elif module_type is None and coefficients is None:
        raise ValueError('No valid input provided, both module_type and '
                         'coefficients are None. module_type can be one of '
                         f'{options}.')
    else:
        raise ValueError('Cannot resolve input, must supply only one of '
                         'module_type and coefficients. module_type can be '
                         f'one of {options}.')

    a1, a2, a3, a4 = coefficients

    mismatch = (a1
                * np.power(clearness_index, a2)
                * np.power(airmass_absolute, a3)
                * np.power(precipitable_water, a4))

    return mismatch
