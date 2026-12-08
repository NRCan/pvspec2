"""
Example: estimate the spectral mismatch factor (SMM) with pvspec2 and pvlib.

pvspec2 needs three inputs: absolute air mass, clearness index and
precipitable water. This script shows one way to obtain them with pvlib, then
calls ``spectral_factor_pvspec2`` and uses the result to compute an effective
irradiance.

The weather data are synthetic (clear-sky irradiance scaled by an invented
cloud factor, with invented temperature and humidity), so that the script runs
offline and needs no data files. Replace them with your own measurements.

Requires pvlib (``pip install pvlib``, or ``pip install ".[examples]"`` from
the repository root).
"""

import numpy as np
import pandas as pd
import pvlib

from pvspec2.pvspec2 import spectral_factor_pvspec2

# ----------------------------------------------------------------------------
# 1. Site and time stamps (one day at 15-minute resolution)
# ----------------------------------------------------------------------------
location = pvlib.location.Location(latitude=45.68, longitude=-73.43,
                                   tz='America/Toronto', altitude=20)
times = pd.date_range('2019-07-15', periods=96, freq='15min',
                      tz=location.tz)

# ----------------------------------------------------------------------------
# 2. Synthetic weather (replace with measured data)
# ----------------------------------------------------------------------------
solpos = location.get_solarposition(times)
clearsky = location.get_clearsky(times)

hours = times.hour + times.minute / 60
clearsky_index = 0.5 + 0.4 * np.abs(np.sin(hours / 3))   # invented cloudiness
ghi = clearsky['ghi'] * clearsky_index
temp_air = 18 + 6 * np.sin((hours - 9) * np.pi / 12)    # degrees C
relative_humidity = pd.Series(65.0, index=times)         # percent

# ----------------------------------------------------------------------------
# 3. The three pvspec2 inputs
# ----------------------------------------------------------------------------
# Absolute (pressure-adjusted) air mass, from the Kasten and Young relative
# air mass.
pressure = pvlib.atmosphere.alt2pres(location.altitude)
airmass_relative = pvlib.atmosphere.get_relative_airmass(
    solpos['apparent_zenith'], model='kastenyoung1989')
airmass_absolute = pvlib.atmosphere.get_absolute_airmass(airmass_relative,
                                                         pressure)

# Clearness index: GHI divided by extraterrestrial horizontal irradiance.
extra_radiation = pvlib.irradiance.get_extra_radiation(times)
clearness_index = pvlib.irradiance.clearness_index(ghi, solpos['zenith'],
                                                   extra_radiation)

# Precipitable water in cm, estimated from air temperature and relative
# humidity (it can also be supplied directly, e.g. from a measurement).
precipitable_water = pvlib.atmosphere.gueymard94_pw(temp_air,
                                                    relative_humidity)

# ----------------------------------------------------------------------------
# 4. Restrict to valid inputs
# ----------------------------------------------------------------------------
# spectral_factor_pvspec2 does not check or clip its inputs. At night the
# clearness index is zero or undefined, which gives infinite or NaN results,
# and values outside the range of the training data are untested (see the
# Limitations section of the paper). Only evaluate the model where the inputs
# are within the training ranges.
valid = (
    (ghi > 0)
    & clearness_index.between(0.04, 1.13)
    & airmass_absolute.between(0.83, 5.68)
    & precipitable_water.between(0.1, 6.35)
)

# ----------------------------------------------------------------------------
# 5. Spectral mismatch factor and effective irradiance
# ----------------------------------------------------------------------------
smm = pd.Series(np.nan, index=times)
smm[valid] = spectral_factor_pvspec2(airmass_absolute[valid],
                                     clearness_index[valid],
                                     precipitable_water[valid],
                                     module_type='multisi')

# The SMM multiplies the broadband irradiance reaching the cells. This example
# uses GHI for simplicity; in practice use plane-of-array irradiance.
effective_irradiance = ghi * smm

print(f"Time steps with valid inputs: {valid.sum()} of {len(times)}")
print(f"SMM range: {smm.min():.4f} to {smm.max():.4f}")
weighted_mean = (smm * ghi).sum() / ghi[valid].sum()
print(f"Irradiance-weighted mean SMM: {weighted_mean:.4f}")
print()
print(pd.DataFrame({
    'ghi': ghi,
    'kt': clearness_index,
    'AMa': airmass_absolute,
    'Pw_cm': precipitable_water,
    'SMM': smm,
    'effective': effective_irradiance,
}).loc[valid].iloc[::8].round(3).to_string())
