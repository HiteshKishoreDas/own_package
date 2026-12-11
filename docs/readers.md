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
| [data_analysis/data_read.py](../own_package/data_analysis/data_read.py) | `get_array` | Combined backend dispatcher, not a fully qualified replacement for the dedicated readers. |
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

The standalone PLUTO reader uses `temp`, not `T`, and returns `dx` with requested
coordinates. Do not assume identical dictionaries across backends. AREPO supports
additional multiphase fields with `_mf` suffixes and may return density/pressure
dependencies alongside a requested temperature. Its `MHD_flag` does not establish
magnetic extraction support; that implementation is commented out.

`hst_data` merges duplicate column names only when the values agree under NumPy's
`allclose`; otherwise it raises. That is not a general time-alignment/interpolation
operation. Derived quantities expect the simulation's matching history schema.

## External and bundled readers

- Dedicated Athena reading imports yt at module load even when the direct
  `athdf` backend is selected.
- [athena_vis_code](../own_package/athena/athena_vis_code/README.txt) is bundled
  Athena++ visualization code; it is not newly authored package infrastructure.
- [pyPLUTO](../own_package/pluto/pyPLUTO/README.txt) is bundled external code
  with local compatibility changes. Do not silently replace its assumptions.
- `read_hdf5` requires h5py. See [Dependencies](dependencies.md) for extras and
  dependencies that experiment paths need beyond the core install.

## Known boundaries

Older field predicates read unrelated fields even for narrow requests. A local
fix is recorded in [ISSUES.md](../ISSUES.md), not retroactively applied to 0.1.0.
The combined Athena dispatcher also has a separate fall-through bug. Prefer the
dedicated reader until that path is repaired and checked. Synthetic reader tests
mock file loading; they do not qualify real Athena/PLUTO/AREPO output files.
