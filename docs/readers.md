# Readers

[Home](index.md) · [Analysis](analysis.md) · [Plotting](plotting.md) ·
[Utilities](utilities.md) · [Dependencies](dependencies.md)

## Choose a reader

| Source module | Entry points | Inputs and outputs |
| --- | --- | --- |
| [athena/data_read.py](../own_package/athena/data_read.py) | `get_array_athena`, `get_array_yt` | Snapshot filename and requested fields; dictionary of arrays. Direct Athena output includes `time`. |
| [athena/history.py](../own_package/athena/history.py) | `hst_data` | One history filename or a list, cell counts, box dimensions, and physics flags; object containing raw/derived history quantities. |
| [pluto/data_read.py](../own_package/pluto/data_read.py) | `get_array` | Snapshot number, output directory, field list, dimensions; dictionary including time and optionally last-snapshot metadata. |
| [arepo/data_read.py](../own_package/arepo/data_read.py) | `get_array_yt`, `get_particle_data`, `extraction_fn` | Filename and fields; grid sampling or particle data through yt and the shared extraction function. |
| [data_analysis/data_read.py](../own_package/data_analysis/data_read.py) | `get_array` | Shared Athena/yt/PLUTO reader, requested-field dictionary, cached derived fields and optional custom callbacks. |
| [athena/athena_hdf5_direct_read.py](../own_package/athena/athena_hdf5_direct_read.py) | `read_hdf5` | Direct HDF5 reconstruction used by the projection experiment. Check mesh assumptions before reuse. |

Readers import [units](utilities.md), while their results feed
[analysis](analysis.md) and [plots](plotting.md). This data flow does not imply
that the reader imports the downstream analysis/plotting modules.

## Field conventions

Common fields are `rho` (density), `prs` (pressure), `coord` (coordinates),
`vel` (velocity components), `B` (magnetic components), `T` (temperature), and
`logT` (base-ten logarithm of temperature). Magnetic fields and tracers also need
the corresponding reader flags. Array shape/axis order is backend-dependent;
inspect returned coordinates and source conventions before comparing datasets.

The PLUTO compatibility entry point retains `temp` and returns `dx` with requested
coordinates. The shared reader also accepts `T`, `temp`, and `logT`. Do not assume
identical array-axis conventions across backends. AREPO remains separate and supports
additional multiphase fields with `_mf` suffixes and may return density/pressure
dependencies alongside a requested temperature. Its `MHD_flag` does not establish
magnetic extraction support; that implementation is commented out.

`hst_data` merges duplicate column names only when the values agree under NumPy's
`allclose`; otherwise it raises. That is not a general time-alignment/interpolation
operation. Derived quantities expect the simulation's matching history schema.

## External and bundled readers

- In development, optional backends load only when selected. The direct Athena
  reader no longer requires yt or pyPLUTO at import time.
- Direct `athdf` file reading needs h5py (`python -m pip install h5py`); install
  yt separately for the yt adapter. Existing extra/LIC compatibility limits are
  listed in [Dependencies](dependencies.md).
- [athena_vis_code](../own_package/athena/athena_vis_code/README.txt) is bundled
  Athena++ visualization code; it is not newly authored package infrastructure.
- [pyPLUTO](../own_package/pluto/pyPLUTO/README.txt) is bundled external code
  with local compatibility changes. Do not silently replace its assumptions.
- `read_hdf5` requires h5py. See [Dependencies](dependencies.md) for extras and
  dependencies that experiment paths need beyond the core install.

## Known boundaries

The 0.1.0 readers contain field-selection/dispatch bugs; the development shared
path replaces those branches. AREPO's separate local predicate fix is tracked
independently in [ISSUES.md](../ISSUES.md). Backend-array ordering, coordinates,
and supported native quantities are not regridded or standardized here. Lazy
field evaluation does not imply lazy file I/O: a backend may still load all its
native quantities. Tiny native Athena and PLUTO file tests supplement mocked
loader tests; neither qualifies every AMR, VTK, coordinate system, or yt dataset.
The yt adapter retains the existing level-0 covering-grid request starting at
`[0, 0, 0]`; no new domain-origin or AMR sampling policy is introduced here.

## Shared reader and custom fields

`get_array` retains the combined reader's filename/snapshot arguments and supports
`method="athena"`, `"yt"` (Athena through yt), or `"pluto"`:

```python
# Requires a simulation snapshot; compile-only documentation example.
import numpy as np
from own_package.data_analysis.data_read import get_array

def speed2(get):
    vel = get("vel")
    return np.sum(np.asarray(vel)**2, axis=0)

out = get_array(
    fn="Turb.out2.00000.athdf", method="athena", fields=["speed2"],
    field_fns={"speed2": speed2},
)
```

A field callback receives `get(name)`, which resolves and caches primitive or
derived dependencies. Only requested results and snapshot metadata are returned;
the velocity dependency above is not automatically exposed in `out`. Callbacks
should not mutate borrowed field arrays. Missing names and dependency cycles
raise `ValueError`; backend file/data errors propagate rather than silently
returning incomplete fields. `field_fns` may override built-in calculations,
but not `time` or `nlast` metadata.

`fields=None` means `all`; a single field string or a list is accepted. `all`
includes coordinates, density, pressure, temperature/log-temperature and velocity,
plus explicitly enabled magnetic/tracer fields. It does not automatically run
custom fields or user-output variables. `B` and `trc` stay gated by `MHD_flag`
and `trc_flag`. `user_var` is an alias for the output key `user_out_var`; Athena
supports `user_var_N` arrays and yt retains its native user-output array. Tracers
are supported for direct Athena and PLUTO, not for the yt adapter.

For PLUTO pass `N`, `dir_name`, and `method="pluto"`; `dim` defaults to 3 in the
shared reader, while the old wrapper retains its default of 2. Filesystem paths
need not end in a slash. `nlast_flag=False` omits last-snapshot metadata and its
extra lookup. The shared reader always returns `time`; the dedicated Athena yt
wrapper still omits it. Dedicated user-output wrappers still return a single
`user_out_var` array without metadata.

### Temperature units are explicit

The shared reader defaults to [utils/units.py](../own_package/utils/units.py),
matching the old combined reader's intended convention. Pass `units=` with a
module/object defining `KELVIN` and `mu` when another normalization is required.
The PLUTO compatibility wrapper explicitly passes
[pluto/units.py](../own_package/pluto/units.py), preserving that reader's intended
convention rather than inheriting whichever short module named `units` happened
to be imported first. Constants themselves are unchanged. This makes the former
import-order ambiguity deterministic; check the simulation normalization before
comparing temperatures from different entry points.
