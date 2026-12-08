---
title: "PVSPEC2: a Python function for estimating photovoltaic spectral mismatch factor"
tags:
  - Python
  - photovoltaic
  - solar
  - modelling
  - spectral mismatch factor
  - spectral irradiance
authors:
  - name: Sophie Pelland
    orcid: 0000-0001-6583-7926
    affiliation: 1
author: "Sophie Pelland\\\n*Natural Resources Canada, CanmetENERGY, Varennes, Canada*"
affiliations:
  - name: Natural Resources Canada, CanmetENERGY in Varennes, Canada
    index: 1
date: December 8, 2026
bibliography: paper.bib
lang: en
---

<!--
Build (run from the paper/ folder; requires pandoc, and a LaTeX engine for the PDF):

    pandoc paper.md --citeproc -s --mathml -c pvspec_style.css -o paper.html   # HTML
    pandoc paper.md --citeproc -o paper.pdf                                    # PDF

If the PDF build reports character errors, add: --pdf-engine=xelatex
To make a single self-contained HTML file, add: --embed-resources
-->

# Summary

Photovoltaic (PV) modules are rated at Standard Test Conditions (STC), with a 
reference Air Mass 1.5 spectral irradiance distribution [@iec60904-3]. Meanwhile, PV
modules in the field operate under widely varying conditions, including varying 
spectral irradiances. Since spectral irradiance data are rare, the impact of
spectral irradiance distribution on PV performance is commonly estimated using
proxy meteorological data that are more widely available [@daxini2024]. The PVSPEC2 model estimates
the impact of spectral irradiance using absolute air mass, clearness index and
precipitable water as inputs, and the spectral mismatch factor (SMM) as output [@iec60904-7].
SMM can be multiplied by the (broadband) plane-of-array irradiance to generate an effective, broadband
STC irradiance that captures the effect of the spectral distribution. 
PVSPEC2 covers seven types of PV modules: two types of cadmium telluride modules, 
monocrystalline silicon modules, multicrystalline silicon modules, amorphous silicon
modules, copper indium gallium selenide (CIGS) modules, and silicon heterojunction modules.

# Statement of need

PVSPEC2 is a new version of the PVSPEC model [@pelland2020]. It differs from
PVSPEC in the ways summarised in Table 1.

Table: Main differences between PVSPEC and PVSPEC2.

| | PVSPEC | PVSPEC2 |
|:--|:--|:--|
| Inputs | Absolute air mass, clear-sky index | Absolute air mass, clearness index, precipitable water |
| Training SMM | Partly based on broadband irradiance | Based only on spectral irradiance data |
| Module types | Six | Seven (adds silicon heterojunction) |

One key difference between the two models is how their training dataset of SMMs was calculated.
When measured spectral irradiance data do not cover the full
wavelength range required, part of the SMM calculation for PVSPEC was
approximated using broadband measurements, making SMM rely on two separate instruments. As discussed in an upcoming
publication [@pelland2027], this two-instrument approach significantly increases the
uncertainty in calculated SMMs. PVSPEC2 was trained on the same underlying
input data as PVSPEC, but SMM was calculated without this approximation (see
"Model description" below).

The PVSPEC2 model also differs in its inputs: it
replaces the clear-sky index by the clearness index, since the ESRA clear-sky model [@rigollier2000] used by PVSPEC does
not have readily available inputs. PVSPEC2 also introduces precipitable 
water as an input, since this variable has been found to influence SMM
significantly under clear-sky conditions [@liu2027]. 

Finally, PVSPEC2 covers seven PV module technologies, whereas PVSPEC covered six.

# Model description

## Spectral mismatch factor

PVSPEC2 predicts the spectral mismatch factor (SMM), which is defined as:

$$
\mathrm{SMM} =
\frac{\int_a^b s(\lambda)\, E_\mathrm{meas}(\lambda)\, d\lambda}
     {\int_a^b s(\lambda)\, E_\mathrm{ref}(\lambda)\, d\lambda}
\;
\frac{\int_c^d s_\mathrm{ref}(\lambda)\, E_\mathrm{ref}(\lambda)\, d\lambda}
     {\int_c^d s_\mathrm{ref}(\lambda)\, E_\mathrm{meas}(\lambda)\, d\lambda}
$$

where $s(\lambda)$ is the spectral responsivity of the PV module,
$s_\mathrm{ref}(\lambda)$ is that of the reference device used to measure broadband irradiance,
$E_\mathrm{meas}(\lambda)$ is the measured spectral irradiance, and
$E_\mathrm{ref}(\lambda)$ is the reference Air Mass 1.5 spectral irradiance distribution [@iec60904-3]. The integrals run over
the wavelength ranges $[a, b]$ and $[c, d]$ over which their respective integrands are non-zero.
For PV system modelling, the reference device
used to measure broadband irradiance is typically a pyranometer, with a spectral responsivity that can be approximated as constant, and therefore dropped from the equation.

Evaluating the integrals requires measured spectral irradiance over the full
wavelength ranges $[a, b]$ and $[c, d]$, which measured spectra do not always
cover. For PVSPEC, the integral of the measured spectrum in the denominator
of the second fraction was replaced by the measured broadband irradiance.
Later work [@pelland2027] showed that this two-instrument approach significantly increases 
the uncertainty of the calculated SMM values. For PVSPEC2, all integrals were calculated 
using only spectral irradiance and spectral responsivity data (see
"Model development" for a description of how the spectra were prepared). 

## Formulation

PVSPEC2 estimates SMM through the following equation:

$$
\mathrm{SMM} = a_1 \, kt^{a_2} \, AM_a^{a_3} \, Pw^{a_4},
$$

where $kt$ is the clearness index, $AM_a$ is the absolute (pressure-adjusted)
air mass, $Pw$ is the precipitable water in cm, and $a_1$ to $a_4$ are
coefficients that depend on the module technology. 

The inputs are obtained as follows:

- **Absolute air mass:** the relative air mass of Kasten and Young
  [@kasten1989], adjusted for site pressure.
- **Clearness index:** the ratio of global horizontal irradiance to
  extraterrestrial horizontal irradiance, estimated following
  [@maxwell1987].
- **Precipitable water:** supplied directly, or estimated from ambient
  temperature and relative humidity [@keogh2004; @gueymard1994; @gueymard1993].

Coefficients are provided for seven module technologies (Table 2).

Table: PVSPEC2 coefficients for each module type, rounded to five decimal places. The values in `pvspec2.py` are given at full precision.

| Module type | Technology | $a_1$ | $a_2$ | $a_3$ | $a_4$ |
|:------------|:-----------|------:|------:|------:|------:|
| `monosi` | Monocrystalline silicon | 0.97744 | -0.05433 | 0.00120 | 0.01062 |
| `multisi` | Multicrystalline silicon | 0.97707 | -0.05491 | 0.00112 | 0.01148 |
| `hjt` | Silicon heterojunction | 0.97424 | -0.04915 | 0.00464 | 0.01103 |
| `asi` | Amorphous silicon | 1.01218 | -0.07387 | -0.02195 | 0.02220 |
| `cigs` | Copper indium gallium selenide (CIGS) | 0.97630 | -0.04211 | 0.00411 | 0.00729 |
| `fs4-1` | First Solar series 4-1 and earlier CdTe | 0.98440 | -0.05900 | -0.00602 | 0.02136 |
| `fs4-2` | First Solar series 4-2 and later CdTe | 0.98556 | -0.07232 | -0.00744 | 0.02107 |

## Model development

PVSPEC2 was developed using the same underlying spectral irradiance and meteorological data
as the PVSPEC model [@pelland2020], as well as the same data quality control procedures. These
data are from six sites in Canada that are part of the CanSIM network [@tatsiankou2017], with spectral irradiance derived from a Spectrafy SolarSIM-G sensor, 
and from sites in Golden (USA) and Almería (Spain) with spectral irradiance measured by EKO WISER spectroradiometers. For the two sites with spectral irradiance measured by EKO WISER spectroradiometers, the VirtuSpec software from Spectrafy was used to extend the spectra 
over the range from 280 nm to 4000 nm.

The PVSPEC2 model training dataset was developed for seven PV module types, as listed in Table 2. Fig. 1 shows the spectral responsivities used for the 
seven modules. The monocrystalline silicon, multicrystalline silicon, CIGS and CdTe responsivities are the same as were used for the PVSPEC model [@pelland2020].
For amorphous silicon, the spectral responsivity from [@alonsoabella2014] replaced that used to train PVSPEC, since its responsivity was more 
typical of amorphous silicon responsivities found in the literature. The silicon heterojunction responsivity was provided by the University of Ottawa for a module being tested there.

SMM was computed for each of the seven PV module types 
at each of the eight sites, using the spectral irradiance and spectral responsivity data and the equation for SMM given above. 

![Normalized responsivities for the seven PV module technologies covered by PVSPEC2](responsivities.png){width=80%}

The methodology for developing PVSPEC2 parallels that used to develop PVSPEC (see [@pelland2020]): Multiple candidate functions 
of one or more of the possible inputs (absolute airmass, clearness index and precipitable water) were compared through a cross-validation exercise 
where functions were trained with data from 7 of the 8 sites, and tested with data from the remaining site, for all permutations of the test site. Coefficients for PVSPEC2 and other non-linear functions were obtained by nonlinear least squares; polynomial candidates were fitted by linear least squares.
Functions were evaluated in terms of the root mean square error (RMSE) in SMM averaged across the 8 test sites, and of the mean across test sites 
of the absolute value of the error (AE) in the irradiance-weighted mean SMM, which captures long-term spectral effects. (Note that one site had a much shorter 
time period of available data, so it was left out of the AE metric). Other factors that influenced model selection were the behaviour of functions 
outside the training data range, and model parsimony (number of coefficients). It is worth noting that some polynomial models that were tested achieved lower RMSEs and AEs on average than PVSPEC2. However, their behaviour outside the training range is less smooth than that of PVSPEC2 as illustrated in Fig. 2. 

![SMM vs. clearness index for the FS4-2 CdTe modules, with a 3rd order polynomial model and PVSPEC2 overlaid on training data. This illustrates that the polynomials have more extreme extrapolation behaviour which could be problematic for predicting SMM with inputs outside those in the training range.](pvspec2_vs_polynomial_for_code_documentation.png){width=80%}

Fig. 3 and Fig. 4 show the mean RMSE and AE across the test sites for the PVSPEC2 model, and compare this to the same 
metrics for the PVSPEC model (retrained with the same training data as PVSPEC2), a simple "No spectral" benchmark where spectral effects are excluded (SMM=1 for all time steps), and the First Solar model [@lee2016] and JRC model [@huld2009] with their published coefficients. The same data are also provided in Tables 3 and 4. PVSPEC2 has lower mean RMSEs than the other benchmark models for all PV technologies; meanwhile, it has the lowest mean AEs for 3 of the seven PV technologies, while PVSPEC or JRC have the lowest AEs for the remaining 4 PV technologies. 

After cross-validation was completed and the PVSPEC2 functional form selected, the final PVSPEC2 model was trained using data from all 8 sites.

![Mean RMSEs across the 8 test sites for PVSPEC2 and different benchmark models, for each PV module technology.](SMM_RMSEs_cross_validation.png){width=80%}

![Mean AEs across 7 test sites for PVSPEC2 and different benchmark models. The Cambridge Bay site was excluded since it has a short training period and significantly higher AEs than all the other sites.](SMM_AEs_cross_validation_no_Cambridge_Bay.png){width=80%}

Table: Mean RMSEs across the 8 test sites for PVSPEC2 and different benchmark models, for each PV module technology. "-" denote cases where the models are not available for a given technology.

| Module type | PVSPEC2 | PVSPEC (retrained) | JRC | First Solar | No spectral |
|:------------|:-----------|------:|------:|------:|------:|
| `asi` | 0.0304 | 0.0320 | - | 0.1183 | 0.0806 |
| `fs4-1` | 0.0185 | 0.0207 | 0.0308 | 0.0444 | 0.0486 |
| `fs4-2` | 0.0174 | 0.0198 | 0.0255 | 0.0570 | 0.0586 |
| `multisi` | 0.0165 | 0.0174 | 0.0184 | 0.0352 | 0.0380 |
| `monosi` | 0.0165 | 0.0173 | 0.0183 | 0.0355 | 0.0374 |
| `hjt` | 0.0181 | 0.0189 | - | - | 0.0346 |
| `cigs` | 0.0180 | 0.0184 | - | 0.0318 | 0.0299 |


Table: Mean AEs across 7 test sites for PVSPEC2 and different benchmark models, for each PV module technology. "-" denote cases where the models are not available for a given technology.

| Module type | PVSPEC2 | PVSPEC (retrained) | JRC | First Solar | No spectral |
|:------------|:-----------|------:|------:|------:|------:|
| `asi` | 0.0043 | 0.0040 | - | 0.0169 | 0.0451 |
| `fs4-1` | 0.0040 | 0.0028 | 0.0057 | 0.0129 | 0.0151 |
| `fs4-2` | 0.0036 | 0.0021 | 0.0103 | 0.0145 | 0.0212 |
| `multisi` | 0.0029 | 0.0035 | 0.0029 | 0.0075 | 0.0067 |
| `monosi` | 0.0031 | 0.0038 | 0.0031 | 0.0085 | 0.0068 |
| `hjt` | 0.0035 | 0.0044 | - | - | 0.0060 |
| `cigs` | 0.0040 | 0.0047 | - | 0.0067 | 0.0058 |

## Limitations

The training data covered the following ranges of the input variables:

- clearness index: 0.04 to 1.13
- precipitable water: 0.1 cm to 6.35 cm
- absolute air mass: 0.83 to 5.68

Behaviour of the model outside these ranges has not been tested. 
The models were also trained with the specific responsivities presented in Fig. 1. Modules of the same PV module technology may have different responsivities than the representative values used here, which would make PVSPEC2 less reliable for those. Finally, PVSPEC2 was trained with data on a horizontal plane, and does not capture the impact of module tilt on SMM. 

## Usage

See the README of the repository for installation and usage examples.

# Validation

Validation of the PVSPEC2 model is in progress, and will include a
comparison to other SMM models.

# Availability

The source code is available at <https://github.com/NRCan/pvspec2> under the
BSD-3-Clause licence. A versioned archive is available on Zenodo
(<https://doi.org/10.5281/zenodo.24982028>).

# Acknowledgements

We wish to thank Alexandre Côté (Natural Resources Canada, CanmetENERGY), Christian Gueymard (Solar Consulting Services) and Yves Poissant (Natural Resources Canada, CanmetENERGY) for providing feedback during the development of this model. We also thank Viktar Tatsiankou (Spectrafy), Stefan Wilbert (DLR), and Afshin Andreas (NLR) for their help with acquiring spectral irradiance and meteorological data. Thanks to Mandy Lewis (University of Ottawa) for providing the silicon heterojunction responsivity data used to train PVSPEC2. Thanks to Michel Bui and Erin Gaucher-Loksts for reviewing this code. Funding for this project was provided by Natural Resources Canada through the Program on Energy Research and Development.

# References
