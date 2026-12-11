# Utilities and conventions

[Home](index.md) · [Readers](readers.md) · [Cooling](cooling.md) ·
[Dependencies](dependencies.md)

## Physical units

[utils/units.py](../own_package/utils/units.py) defines fixed code-unit scales:

| Quantity | Source setting |
| --- | --- |
| Length | 1 kiloparsec, using `CONST_pc * 1e3` in cgs |
| Time | 1 million years, using `CONST_yr * 1e6` in seconds |
| Density | `CONST_amu` in cgs mass density |
| Velocity | Code-length scale divided by code-time scale |
| Temperature conversion | `KELVIN`, combined with the dimensionless mean molecular weight `mu` |
| Composition | Fixed hydrogen/metal fractions from `Xsol=1`, `Zsol=1`; helium is the remainder |
| Adiabatic index | Both `g` and `gamma` are set to five-thirds |

`temperature(rho, prs)` converts code density/pressure into temperature using
these constants. `B_mag_fn` estimates magnetic-field magnitude from flow inputs
under the code's stated pressure convention. Do not change these global scales
or composition without identifying the simulation's matching normalization.

[pluto/units.py](../own_package/pluto/units.py) is a separate file. Older short
imports named `units` can resolve differently depending on import order and
`sys.path` edits. The development shared reader and PLUTO compatibility wrapper
now use explicit imports/unit selection; see [Readers](readers.md). Other older
modules still need their import path traced before interpreting temperatures.

## Other helpers

- [timer.py](../own_package/utils/timer.py): `timer` decorator prints elapsed
  wall time and returns the wrapped function's result.
- [v_turb.py](../own_package/utils/v_turb.py): hydrodynamic/magnetic turbulent
  velocity and injection-rate estimates, sound speed, and contour experiments.
  Constants depend on the chosen units/calibration; these are not unit-free fits.
- [computing](../own_package/computing/): fractal, PDE, and electrostatic
  experiments. Inspect source and top-level behavior before execution.

## Checks and evidence

Run tests from the repository root with `MPLBACKEND=Agg python -m pytest tests -q`.
The Athena/PLUTO placeholder tests do not load real simulation files. Reader
regressions mock backend file loading; projection tests compare against old loop
rules; a PNG render check verifies assigned coordinates/colors and file creation.
None of these alone establishes scientific correctness on a production dataset.

See [release notes](../RELEASE.md) for 0.1.0 validation and
[ISSUES.md](../ISSUES.md) for later committed versus uncommitted work.
