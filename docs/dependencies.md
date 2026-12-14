# Dependency map

[Home](index.md) · [Readers](readers.md) · [Analysis](analysis.md) ·
[Plotting](plotting.md) · [Cooling](cooling.md) · [Utilities](utilities.md)

## Reading the graph

Arrows below mean **imports/uses**, not the direction data moves. This is a
focused map of reusable/core paths, not an exhaustive call graph for every
experiment and vendored file. Obsidian's graph of the linked guide pages is
navigation; use the source-level edges here for actual import direction.

```mermaid
flowchart LR
    ar[athena.data_read] --> av[athena_vis_code.athena_read]
    ar --> un[utils.units]
    ar --> mix[data_analysis.data_read]
    pw[pluto.data_read] --> mix
    pw --> pu[pluto.units]
    pu --> lf[pluto.lamfn]
    mix[data_analysis.data_read] --> av
    mix --> pp[pluto.pyPLUTO]
    mix --> un
    hist[athena.history] --> ao[data_analysis.array_operations]
    spec[data_analysis.power_spectrum] --> np[external NumPy]
    run[athena.run_files] --> fs[stdlib pathlib and re]
    turb[data_analysis.turbulence] --> ao
    coh[data_analysis.coherence] --> ao
    coh --> sto[data_analysis.structure_tensor_own]
    coh --> st[external structure_tensor]
    cl[data_analysis.clump_analysis] --> p3[plot.plot_3d]
    line[plot.plot_2d_line] --> ao
    line --> txt[plot.text]
    present[plot public interface] --> style[plot.style]
    present --> col[plot.color]
    present --> exp[plot.export]
    exp --> audit[plot.audit]
    exp --> layout[plot.layout]
    col --> cmc[external cmcrameri and CMasher]
    img --> layout
    img[plot.plot_2d_image] --> un
    cool[cooling.cooling_fn] --> un
    cool --> fit[cooling.power_law_fit_max]
    ex[plot.render_example] --> proj[plot.projection_render]
    ex --> pool[plot.parallel]
    ex --> hd[athena.athena_hdf5_direct_read]
```

These edges were checked against source imports, including explicit `sys.path`
insertion. Short module names such as `units` and `data_read` are runtime-path
dependent: the diagram names their intended files, not a guarantee that arbitrary
import order resolves identically.

## Source-level reference

| Importing module | Internal dependencies | Important external requirements |
| --- | --- | --- |
| [Athena reader](../own_package/athena/data_read.py) | Shared reader, bundled athena_read, utils units | NumPy; h5py for direct athdf or yt only when selected |
| [History](../own_package/athena/history.py) | Array operations | NumPy; SciPy through array operations |
| [PLUTO reader](../own_package/pluto/data_read.py) | Shared reader, explicit pluto units/lamfn | NumPy and bundled reader requirements |
| [AREPO reader](../own_package/arepo/data_read.py) | Utils units | NumPy, yt |
| [Combined reader](../own_package/data_analysis/data_read.py) | Bundled athena_read/pyPLUTO loaded on demand, utils units | NumPy; h5py or yt only for the selected backend |
| [Clumps](../own_package/data_analysis/clump_analysis.py) | plot_3d | NumPy, SciPy, NetworkX, scikit-learn, Matplotlib, CMasher |
| [Coherence](../own_package/data_analysis/coherence.py) | Array operations, local tensor implementation, timer | structure_tensor, NumPy, Matplotlib, CMasher |
| [Velocity statistics](../own_package/data_analysis/velocity.py) | helpers | NumPy, SciPy, Matplotlib; caller-provided yt-style data |
| [Power spectra](../own_package/data_analysis/power_spectrum.py) | None | NumPy FFT and binning; no reader or plotting dependency |
| [Run-file generators](../own_package/athena/run_files.py) | None | Python stdlib pathlib/re; no scan imports or scheduler execution |
| [2-D images](../own_package/plot/plot_2d_image.py) | Units, timer | NumPy, Matplotlib, CMasher; LIC only when requested in development |
| [2-D lines](../own_package/plot/plot_2d_line.py) | Array operations, existing text path-effect helper | NumPy, Matplotlib, CMasher; SciPy through array operations |
| [Projection](../own_package/plot/projection_render.py) | None | NumPy; stdlib concurrent.futures |
| [Presentation API](../own_package/plot/__init__.py) | style, color, layout, effects, export, audit | Matplotlib, NumPy, CMasher, cmcrameri; packaged fonts/palettes; external TeX only if selected |
| [Cooling](../own_package/cooling/cooling_fn.py) | Units, fit coefficients, cooling tables | NumPy |
| [Projection example](../own_package/plot/render_example.py) | Projection, process-pool helper, direct HDF5 reader | NumPy, Matplotlib, CMasher, h5py; hardcoded data paths |

## Installation metadata versus runtime needs

[pyproject.toml](../pyproject.toml) declares the installation requirements:

| Selection | Added dependencies beyond core |
| --- | --- |
| Core | NumPy, SciPy, Matplotlib, CMasher, cmcrameri |
| `plot` | LIC |
| `athena` / `pluto` | yt and LIC |
| `data_analysis` | yt, LIC, structure-tensor, NetworkX, scikit-learn |
| `test` | pytest |

The LIC extra does not resolve in the tested Python 3.14 environment. Do not
interpret an extra name as certification of its whole optional dependency stack.
The old [setup_legacy.py](../setup_legacy.py) is historical; it is not the active
PEP 517 build configuration.

[.gitmodules](../.gitmodules) declares a structure-tensor fork at
`own_package/utils/structure_tensor_fork`; the fork is not bundled into the wheel.
`coherence.py` prepends that location and imports `structure_tensor`, so a local
fork can take precedence over an installed distribution. Verify which one is
loaded before comparing scientific/performance results.

Some dependencies occur only in experiments and are not fully described by these
extras: Pillow image tools, h5py direct reading, kmapper morphology experiments,
pandas/PyTables in the unfinished yt batch script, external ffmpeg, cluster
schedulers, and the separate Rust Cargo build. NumPy/Matplotlib can pull some
packages transitively; that does not make every experiment a supported core API.
