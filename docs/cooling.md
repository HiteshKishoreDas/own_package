# Cooling

[Home](index.md) · [Utilities](utilities.md) · [Analysis](analysis.md) ·
[Dependencies](dependencies.md)

## Source and functions

[cooling_fn.py](../own_package/cooling/cooling_fn.py) imports
[units.py](../own_package/utils/units.py) and
[power_law_fit_max.py](../own_package/cooling/power_law_fit_max.py).

| Entry point | Behavior |
| --- | --- |
| `Lam_fn(T, Zsol=1.0, Lambda_fac=1.0)` | Scalar tabulated cooling interpolation, using hydrogen/metal contributions in `CT_WSS09.dat`. Returns zero outside table temperature bounds. |
| `Lam_fn_powerlaw_pwlf_fit` | Piecewise power law loaded from the packaged text fit. |
| `Lam_fn_powerlaw` | Piecewise fit from the local fit coefficients. |
| `tcool_calc(rho, T, ..., fit_type="max", custom_fn=None)` | Scalar cooling time in the code-time unit; density in the code-density unit, temperature in kelvin. `continuous` selects tabulation; `custom` requires a compatible callable. Invalid fit selection or zero cooling returns NaN. |
| `Lam_range()` | Reads table bounds using a working-directory-relative filename; unlike the primary interpolation path, it is not independent of the current directory. |

`Zsol` is the metallicity multiplier and `Lambda_fac` scales the cooling function.
These are function inputs, not a general update to the fixed composition in
[Utilities](utilities.md). Do not silently interpret code-density values as cgs
density or code cooling times as seconds.

## Runnable scalar example

```python
import numpy as np
from own_package.cooling.cooling_fn import Lam_fn

cooling = Lam_fn(1e5)
assert np.isfinite(cooling)
assert cooling > 0
```

Tables and fit text are packaged resources, not files to recreate in the user's
working directory. Existing `Lam_fn` calls load the table per call; performance
work must preserve table/fit choice and out-of-range semantics. These functions
are scalar-oriented; do not assume arbitrary NumPy broadcasting works throughout.

The other [cooling source files](../own_package/cooling/) are fit-generation and
comparison experiments. They may require additional packages, local files or
top-level execution. Reading their source is not a physical validation of the fit.
