# Post-0.1.0 issues

2026-12-14: All GitHub issues closed after focused commits and work reports.
Preparing v0.2.0 from those commits; unrelated AREPO/3D-render edits excluded.
See RELEASE.md for release scope, checks and known qualification limits.

## GitHub task #1 — generators complete; commit, report and closure authorized

2026-12-12. Resumed #1. Exact local filename/Spotlight and GitHub code searches
still found nothing. Inspected trees of likely user-owned simulation/script
repositories and found both originals in the private scripts_for_everything repo,
under athena/parameter_scan_scripts. Read create_job_script.py, create_input.py,
their para_scan settings and the to_run_em_all caller; no source code was run.
Earlier absence reports were limited search results, not proof the files did
not exist. No run-specific private configuration/templates were copied.

Added one stdlib-only `athena/run_files.py` module, consolidating the duplicate
literal tag writers while retaining `jobscript_new` and `input_new` names:

- Both take resolved dictionaries plus explicit template/output paths, preserving
  !!NAME!! tags. Caller selects scan indices, filenames and physical parameters;
  there are no para_scan/global imports or hidden scheduler/cluster defaults.
- `input_new` preserves the original disabled-field branch: B_flag=False/0 sets
  B_X/B_Y/B_Z to 0.0 without mutating caller settings. Missing magnetic values
  remain errors when enabled and requested by the template.
- Common writer rejects missing/None values and unresolved tags before creating
  output. Literal replacement preserves shell braces/variables and does not
  evaluate strings or recursively expand replacement tags.
- Existing output files are protected by exclusive creation; parent directories
  must already exist. No folder copying, compilation, module sourcing, scheduler
  invocation or execution was migrated from the old runner.

Regression first failed because the module was absent, then passed. Worktree
suite: 56 tests pass. Three focused checks cover original job-tag names,
non-execution markers, shell variables, shell syntax via bash -n only, selected
input values, magnetic flags, unchanged settings, missing/unresolved values and
no-clobber behavior. No actual Athena parser or production cluster qualification
claimed. Templates were not in the inspected source tree; caller supplies them.
Docs: 142 relative links resolve; nine safe examples execute; two file-dependent
recipes compile only. Whitespace check passes. User authorized committing #1,
reporting the work and closing it. No branch push/release requested. Unrelated
AREPO/scatter edits remain excluded.
Exact staged #1 snapshot: 54 tests pass without unrelated source edits/tests;
the known bundled pyPLUTO docstring warning is unchanged.

## GitHub task #7 — committed 82daea5 and closed

Selective screenshot commit 82daea5 created, reported and #7 closed as completed;
verified CLOSED at 2026-12-11T20:06:38Z. Exact staged snapshot had 51 passing tests.
No branch push. Earlier implementation evidence follows.

## GitHub task #7 — selective screenshots complete; commit, report and closure authorized

2026-12-11. User confirmed PNG/JPEG as primary inputs and approved neutral
text/background/gray curves all inverting together, with colored curves also
made lighter for black presentations. Optional explicit recoloring retained.
No semantic black-text/black-curve separation or masks required by that rule.

Added `dark_plot` beside the existing image helpers, using NumPy/Pillow:

- Near-neutral classification uses RGB channel spread (`neutral_tol=12`), not
  brightness, so dark saturated curves are not whitened as text. Neutral pixels
  invert; colored pixels lift toward white with adjustable `lighten=0.35`.
- Optional named/hex/byte-RGB `color_map` matches original pixels within per-channel
  `color_tol=20`, applies exact target colors, and uses first-match/non-cascading
  precedence. Mapping is global by pixel color, not a claim of curve recognition.
- Read-only source, EXIF orientation respected, alpha preserved, dimensions not
  resampled, returned Pillow image saved explicitly by the caller. Grayscale and
  JPEG inputs become RGB. Existing full inversion/legacy fn_dark remain available.
- Removed the module's global override increasing Pillow's image-size limit;
  normal decoder safeguards remain active. Full-image arrays are deliberate;
  tile processing deferred unless large images become memory-bound.

Regressions first failed because the helper was absent, then passed. Full
worktree suite: 53 tests pass. Four new checks cover exact neutral inversion,
dark-blue hue/lightness, unchanged source image, lighten=0 preservation, exact
mapping precedence, alpha, real JPEG/grayscale PNG I/O, and invalid options.
Converted and visually inspected the existing external GO_2021 plot: black
background/light text/axes and lighter original-hue curves. This does not prove
perfect handling of all JPEG/anti-aliased/pastel/tinted-paper pixels; tolerances
are explicit and docs state the pixel-classification limit.

Docs: 139 links resolve, eight examples execute, two file-dependent recipes
compile only. No new backend/dependency, vector/PDF processing, commit, external
issue report or closure during implementation. User now authorized committing,
reporting and closing #7. Unrelated AREPO/scatter edits remain excluded; no branch
push requested.
Exact staged #7 snapshot: 51 tests pass without unrelated AREPO/scatter edits or
their tests. Bundled pyPLUTO retains the known invalid-escape docstring warning.

## GitHub task #7 — earlier clarification record

2026-12-11. User resumed #7 with a more specific requirement: invert external
plot text/background while keeping curves unchanged, optionally recoloring
curves. Asked which input formats to support (raster versus vector) and whether
indistinguishable black/gray raster curves may use a protection mask or require
best-effort automatic detection. These answers affect the actual algorithm and
preservation claims; no new image code written while they are pending.

Read existing `plot/image_reverse.py` and its call sites. `image_reverse` inverts
all colors; `fn_dark` thresholds brightness and can whiten dark-colored curves,
so neither already implements the requested preservation. Proposed an explicit
old-color/new-color mapping for optional recoloring. Do not claim a raster
algorithm can always distinguish identical black text and curve pixels.
Unrelated AREPO/scatter edits preserved. No issue closure or external report.

## GitHub task #10 — kwargs forwarding complete; commit, report and closure authorized

2026-12-11. User requested live #10 with /shit-coder. Issue has only the example
of a kwargs dictionary forwarded to NumPy/Matplotlib, no additional comments.
Traced multiline/histogram callers and already existing forwarding helpers.
Focused on the multiline entry point and the reusable histogram calculation;
no blanket rewrite of unrelated scientific or plotting APIs.

- `plot_multiline` now has two explicit data arguments, optional `kwargs=None`,
  direct keyword overrides, and a short compatibility adapter for all former
  optional positional slots. Genuine method controls are popped before native
  kwargs are forwarded. Its result dictionary is unchanged.
- Copied common defaults and explicit options normalize aliases separately using
  Matplotlib's own Line2D alias handling; direct lw/ls/c can override dictionary
  linewidth/linestyle/color. Per-curve color/label lists still take precedence
  over common native defaults. No mutable default dictionaries or new framework.
- `calc_histogram_1d` forwards direct NumPy options as well as its existing kwargs
  dictionary. Direct values override copied defaults; old positional slots stay
  supported. The old unused norm option remains unused; no silent scientific
  normalization change. Linewidth defaults now follow rcParams at call time.
- Initial regressions reproduced the long signature, missing dictionary support,
  duplicate line labels, and rejected native NumPy keyword arguments; all pass.

Full worktree suite: 49 tests pass. New checks include signature contraction,
actual line properties/rendering, direct alias precedence, non-mutating defaults,
legacy positional calls, duplicate arguments, and weighted/density NumPy results.
Docs: 137 relative links resolve; eight self-contained examples execute headlessly;
one real-file recipe compiles only. Whitespace check passes. #10 changes are
ready for the user-authorized commit, work report and issue closure. No branch
push/release requested. Prior AREPO/scatter source/tests are preserved and outside
this issue.
Exact staged #10 snapshot: 47 tests pass without unrelated AREPO/scatter edits
or their tests. The bundled pyPLUTO docstring SyntaxWarning remains unchanged.

## GitHub task #9 — committed 32b7c94 and closed

Created focused commit 32b7c94, posted the work report and closed #9 as completed;
verified CLOSED at 2026-12-11T19:38:10Z. Exact staged snapshot: 43 tests pass.
No branch push/release. Earlier implementation evidence follows.

## GitHub task #9 — line helpers complete; commit, report and closure authorized

2026-12-11. User requested finishing #8 and proceeding to the next issue. Read
live [#9](https://github.com/HiteshKishoreDas/own_package/issues/9); no comments.
It asks for standalone plotting subfeatures (outline example) and a multiline
loop calling reusable functions. Traced multiline call sites and existing path
effects before editing. Continued /shit-coder style; no classes/new dependency.

- Added `line_outline` on existing Matplotlib Line2D artists, reusing the existing
  text module's Stroke/Normal implementation rather than duplicating effects.
- Added `plot_line` for one curve on caller axes: native Matplotlib kwargs,
  shared scaling/smoothing, outline, and a returned native line artist.
- Reduced the multiline drawing loop to one `plot_line` call per curve; retained
  keyword names/positional order, fig/ax reuse and the old result dictionary.
- Per-curve options are prepared outside the loop, without mutating caller
  normalization dictionaries. Per-curve normalization lists are now honored
  (previously ignored); integer widths and NumPy color arrays now work. Numeric
  colors use native Normalize, including constant values; named colors stay exact.
- Valid smoothing keeps the old odd-window/center-sample convention; invalid
  windows/scales fail explicitly. Explicit marker kwargs retain precedence over
  the marker flag default. Removed unused imports/path edits and noisy debug
  prints from this module; preserved its existing __main__ demonstration.
- This is the concrete multiline/outline refactor, not a promise that every
  plotting routine or old experiment is refactored. #10's multiline API redesign
  is not folded in. No simulation data or physical normalization policy changed.

Regressions first failed because helpers were absent, then passed. Full worktree
suite: 45 tests pass. Focused tests cover native data/color preservation, outline
width/effect composition, exact smoothed/scaled values, per-curve styles/widths,
markers and explicit-marker precedence, actual helper delegation, non-mutating
settings, invalid input and real PNG output. No cross-version pixel-identity or
manual visual review claimed. Docs: 136 links resolve, seven self-contained
examples execute headlessly, one file-dependent example compiles only; whitespace
check passes. User authorized the focused commit, GitHub report and closure.
Prior AREPO/scatter edits are preserved and not part of this refactor. No branch
push requested.
Exact staged #9 snapshot: 43 tests pass without unrelated AREPO/scatter edits or
their uncommitted tests; the bundled pyPLUTO docstring warning is unchanged.

## GitHub task #8 — committed a9af86c and closed

Created focused commit a9af86c, posted the work report and closed #8 as completed;
verified CLOSED at 2026-12-11T19:17:45Z. Exact staged snapshot: 39 tests pass.
No branch push or release. Earlier implementation evidence follows.

## GitHub task #8 — power spectra complete; commit, report and closure authorized

2026-12-11. User requested #8 with /shit-coder. Read live issue/comments (none).
Searched existing FFT/spectrum code: the electrostatic experiment has a specific
1-D Poisson solve, not a reusable spectrum API. Added two plain NumPy functions
in `data_analysis/power_spectrum.py`; no new dependencies or plotting framework.

- `power_spectrum(arr, spacing=1.0)` returns full-shape mode power and angular
  wavenumber magnitude in native FFT order. Full complex FFT with forward
  normalization gives total power equal to mean-square input. No implicit mean
  removal, windowing, shift, one-sided doubling or density normalization.
- Positive scalar or per-array-axis spacing supplies the physical grid scale.
  Regular Cartesian numeric arrays of any positive dimensionality are supported,
  including complex data; invalid/empty/nonfinite input is rejected.
- Separate `radial_spectrum` reduces matching 2-D/3-D spectra into bin-local sums,
  mode means/counts, mean wavenumber and bin edges. Custom edges must cover every
  mode. The last edge is included; empty bins have zero totals/counts and NaN
  means. No automatic spherical factor or assumed complete angular coverage.
- Tests first failed because the module was absent. An additional large-DC test
  demonstrated weighted-histogram cumulative subtraction erasing a separate
  resolved small shell; switched to NumPy searchsorted/bincount bin-local sums,
  retaining bin boundaries and all-mode conservation. No bespoke FFT/binning engine.

Full worktree suite: 41 tests pass, including Parseval checks from 1-D through
4-D, known cosine peak positions/amplitudes, physical unequal spacing, translation
invariance, constant/complex/Nyquist modes, 2-D/3-D shell conservation, empty bins,
the large-DC/small-shell regression and invalid inputs. Docs define normalization,
units, sampling assumptions, shell totals versus means/densities, and caveats.
133 relative links resolve; six Python examples execute; one real-snapshot recipe
compiles only. Whitespace check passes. No production turbulence/sampling-law
validation claimed. User authorized committing/reporting #8 and closing it,
then proceeding to the next issue. No branch push/release requested. Prior
AREPO/scatter source/tests are preserved and outside this issue.
Exact staged spectrum snapshot: 39 tests pass without those unrelated source
edits/tests. Bundled pyPLUTO retains its pre-existing docstring SyntaxWarning.

## GitHub task #6 — committed f80cf3f and closed

Status update: focused commit f80cf3f created; work report posted and GitHub #6
closed as completed, verified 2026-12-11T08:56:24Z. Exact staged snapshot had 29
passing tests independent of unrelated edits. Branch not pushed. Earlier details
below preserve pre-commit evidence.

## Queue update — 2026-12-11

User explicitly deferred GitHub #7 (external-image inversion); no implementation
or closure attempted. #1 remains deferred as well. Next live open issue is
[#8](https://github.com/HiteshKishoreDas/own_package/issues/8): N-dimensional
array power spectrum and matching wavenumber arrays, plus a separate reduction
from 2-D/3-D spectra to 1-D. No #8 changes started.

## GitHub task #6 — unified readers complete; commit, report and closure authorized

2026-12-11. User requested trying live [#6](https://github.com/HiteshKishoreDas/own_package/issues/6)
with /shit-coder. Scope: combine Athena/PLUTO reading and make adding fields easier,
possibly with a field-name/function dictionary. Traced all reader callers and
existing uncommitted predicate fixes before editing.

- Reused `data_analysis/data_read.py:get_array` as the shared entry point, replacing
  repeated field-by-backend branches with native field dictionaries and shared
  derived temperature functions. No new reader class/factory/backend framework.
- Added opt-in `field_fns` callbacks receiving cached `get(field)` access. Only
  requested outputs and metadata are exposed. Missing names, cyclic dependencies,
  invalid backends/arguments and metadata overrides fail explicitly.
- Dedicated Athena and PLUTO APIs now delegate through thin wrappers, retaining
  their argument defaults, legacy time/nlast/user-variable returns, PLUTO `temp`
  spelling and coordinate `dx` side output. No array reordering or regridding.
- Optional backend imports are lazy; direct Athena no longer imports yt or
  pyPLUTO unnecessarily. Replaced PLUTO `eval` extraction with `getattr`.
- Shared temperature conversion defaults to utils units; a caller can supply
  `units=`. The legacy PLUTO wrapper explicitly uses its own units file. Changed
  that file's lamfn import to its package-qualified path, leaving constants alone.
  This removes prior import-order ambiguity rather than guessing one universal
  simulation normalization. Native magnetic/tracer flags remain explicit.
- Fixed combined-Athena dispatch fall-through as part of routing all backends
  through the shared extractor. PLUTO directories are normalized for its bundled
  filename concatenation; omitted combined PLUTO dim now actually defaults to 3.
  The standalone wrapper still defaults to 2. AREPO remains outside this refactor.

Initial regression failed importing the old combined reader without yt. Final
worktree suite: 31 tests pass. Checks include three mocked backend adapters,
single/all/empty fields, custom dependency caching/opt-in, cycles, unknown fields,
explicit unit overrides, old wrappers, disabled nlast lookups, and argument errors.
Also created and read actual tiny PLUTO grid/binary files and one-block Athena
HDF5 files using the unmocked bundled readers. h5py was installed only into the
existing disposable test environment. Native Athena test skips if h5py is absent.
No production/AMR/VTK/real-yt dataset qualification claimed. The existing yt
level-0, zero-origin sampling policy was preserved, not redesigned.

Updated reader, dependency and utility guides. 129 relative links resolve and five
self-contained Python examples execute; the new
snapshot-dependent recipe was compiled but not executed as documentation. It is
covered separately by adapter/native-file tests. No numerical changes to AREPO
or scatter code for this issue. User authorized committing the unified-reader
work, reporting it on GitHub, and closing #6. Unrelated AREPO/scatter code and
their earlier uncommitted tests are excluded; no branch push requested.
Exact staged snapshot: 29 tests pass without those unrelated files. A bundled
pyPLUTO docstring emits a pre-existing invalid-escape SyntaxWarning on Python 3.14;
no vendored documentation edits made for this issue.

## GitHub task #5 — committed 3921027 and closed

Status update: enstrophy commit 3921027 created; completion summary posted and
GitHub #5 closed, verified 2026-12-11T07:20:16Z. Branch not pushed. The section
below preserves pre-commit implementation evidence.

## GitHub task #5 — enstrophy complete; commit, report and closure authorized

2026-12-11. Read live [#5](https://github.com/HiteshKishoreDas/own_package/issues/5):
"Add feature for Enstrophy from the data"; body "Maybe in data_read.py?", no
comments. Searched existing code for curl/vorticity/enstrophy; only the existing
NumPy gradient wrapper was available. Used shit-coder style and added one plain
`enstrophy(vel_list, spacing, axes=None, periodic=False)` function beside it.
It accepts reader velocity arrays without introducing backend-specific imports
or changing the uncommitted reader fixes.

Convention: local half-squared vorticity magnitude, no density weighting or
automatic mean/volume integral. Supports two-component 2-D and three-component
3-D real fields on uniform Cartesian grids. Explicit positive cell steps and
physical-to-array axis mapping prevent implicit unit-spacing/axis assumptions.
Periodic mode uses centered wrapped derivatives on all axes; nonperiodic mode
reuses gradient with second-order edge stencils. At least three cells per axis.
Shape/spacing/axis errors are rejected; NaN velocity values propagate. Raw AMR,
particles, curvilinear/nonuniform grids and singleton axes are outside this API.

Regression first failed because the function was absent, then passed. Analytic
checks: solid rotation about z and all three axes; unequal spacings and reversed
array order; 2-D rotation; constant/linear/cross-term potential flows; invalid
inputs; periodic sine-shear convergence. Maximum errors decreased from
0.0063925846 at 32 cells to 0.0016043180 at 64 cells, consistent with second order.
Full worktree suite: 21 tests pass. Exact staged snapshot without unrelated
reader/scatter edits or their tests: 19 tests pass, including all four enstrophy
checks. Documentation: 125 relative links resolve, all five
Python examples execute headlessly; whitespace check passes. Updated analysis
guide defines the convention, units, boundaries and a reader-output usage path.
No production dataset validation claimed. User requested the enstrophy commit
first, then a GitHub work summary and closure. The focused commit excludes all
unrelated reader/scatter edits. No branch push requested.

## GitHub task #4 — committed 645d5b0 and closed

Status update: documentation commit 645d5b0 created; completion summary posted
and GitHub #4 closed as completed, verified 2026-12-11T06:58:45Z. Branch not pushed.
The section below preserves pre-commit implementation evidence.

## GitHub task #4 — documentation complete; commit and closure authorized

2026-12-11. Read live [#4](https://github.com/HiteshKishoreDas/own_package/issues/4):
documentation with cross-references and module dependencies, optionally Obsidian.
No comments add requirements. Added seven linked Markdown guides under `docs/`:
index, readers, analysis, plotting, cooling, utilities, and dependencies. README
links to the index. Dependency arrows are actual imports/uses; separate prose
explains data flow and path-dependent import resolution. The module map is focused
on core/reusable paths, not an exhaustive generated call graph or scientific audit.

Plain relative links and Mermaid work without a documentation build or Obsidian
plugins. Explained how to open the repository as a vault and distinguish its
navigation graph from the explicit import map. No private vault configuration.
Source tables were checked against the real functions/imports rather than naming
unsupported APIs. Marked experiments, bundled code, optional dependency issues,
and local/uncommitted fixes separately from released functionality.

Validation: 123 relative links resolve across README and the seven guides; four
Python examples execute headlessly on the existing Python 3.14 environment;
git diff whitespace check passes. No real-dataset, Obsidian UI, or Mermaid visual
validation claimed. Documentation-only change; no runtime edits for #4. Left
previous reader/scatter code changes untouched. User authorized the documentation
commit, a GitHub completion summary, and issue closure. No branch push requested.

## GitHub task #2 — committed ed1a8d4 and closed

Status update: commit ed1a8d4 created; GitHub #2 closed as completed, verified
2026-12-11T06:49:43Z. Branch not pushed. The sections below preserve the
implementation and investigation evidence from before that commit/closure.

### Correct target and implementation — 2026-12-11

User identified `plot/projection_render.py` as the intended target. Work now
addresses that existing projection, not the earlier Matplotlib scatter path.
Used shit-coder style: plain NumPy arrays, a small local accumulation function,
and the stdlib thread pool; no new backend, dependency or class hierarchy.

- Added optional `workers=1` to `project_along_normal`; larger counts split
  point accumulation within ONE image. Each worker owns its image; ordered
  summation avoids races and preserves deterministic chunk reduction.
- Removed Python per-point projection/deposition loops. Batched vector dot
  products retain the original dot operation at pixel boundaries. A naive
  multiply/sum attempt moved points to neighboring pixels at diagonal views;
  rejected it and added diagonal/cubic-grid regression coverage.
- Nearest and CIC formulas, camera convention, image centering/size and optional
  alpha multiplication remain unchanged. CIC here means the pre-existing
  cloud-in-cell assignment rule, not a newly corrected/redefined kernel.
- Floating accumulation order can differ at roundoff level. Tested images
  match the original loop reference within relative/absolute tolerance 1e-12.
  Invalid worker budgets, unknown modes, and empty point selections raise
  explicit errors rather than starting work or returning misleading zeros.
- Added `N_proj_workers=1` to the existing render example; users must budget
  outer frame processes times inner threads. Alpha passing remains commented
  out in that example as before; do not silently change its image semantics.

Synthetic benchmark: 64 cubed, seed 21, view `[0.7, 0.8]`, no alpha, three trials,
median wall seconds. Original copied before editing; output checked on every run:

| Mode | Original | Vectorized serial | 2 threads | 4 threads |
| --- | ---: | ---: | ---: | ---: |
| nearest | 0.878599 | 0.022358 | 0.020777 | 0.020136 |
| CIC | 3.576603 | 0.035710 | 0.028447 | 0.025233 |

Most speedup is vectorization; threading adds modest benefit here and is not
guaranteed faster on other hardware/volumes. Timings cover projection only,
not HDF5 loading or PNG encoding. Private image memory scales with worker count;
tiling is deferred unless image sizes make that memory-bound.

Regression in `tests/plot/test_projection.py` compares cubic/asymmetric arrays,
25 axis/diagonal/random views, alpha/no alpha, repeated points, 1/2/3 workers,
all per-pixel values and total projected sum against an independent loop
reference. Full suite: 17 tests pass; git diff whitespace check passes. No real
simulation dataset validation, publication, or GitHub closure claimed. All
User requested committing the projection implementation and closing GitHub #2.
The focused commit excludes the unrelated reader and Matplotlib-scatter edits.
No branch push requested; release v0.1.0 is untouched.

### Reinspection correction

User clarified transfer functions plus camera, then requested a thorough search.
The earlier categorical claim of no volume-rendering code was too broad. Existing
transfer-controlled rendering is present:

- `plot/plot_3d.py:poly_alpha`, `lin_alpha`, `make_color`, and
  `render_scatter_3d` implement scalar-to-opacity/color mapping and camera view.
  `full_render` assembles four layers with different opacity/point-size settings.
- `athena/cup_render.py` is the older four-layer driver. The Git history records
  transfer-function code in a6f2f30 (2022-08-26), Athena render wrapper in 841add8
  (2022-08-30), cup_render in 6a22570 (2022-09-09), and moving cup_render into
  full_render in 272adcb (2023-02-13). This predates/matches the 2022-10-25 issue
  except for the later full_render refactor. The issue does not name a function;
  identifying this chain as its target remains an inference.
- `plot/render_example.py` contains `alpha_func`, camera angles, and a process
  pool across frames. `projection_render.py` optionally alpha-weights projected
  values. The example currently comments out passing that alpha argument.
- Rust main reads/assembles HDF5 arrays and writes NPY; it is not itself the
  camera/transfer renderer.

Searched worktree, original checkout (including ignored/untracked source), the
other available repository, both remote branch tips, rendering path history,
and available history for common volume-rendering API names. Read the rendering
drivers and core implementations, not just filenames. Did not find a separate
ray-marching/scene backend in these scopes. This does NOT negate the existing
transfer-controlled rendering or establish that no other external copy exists.

The earlier benchmark used one default-opacity scatter layer, NOT full_render's
four transfer-controlled layers, so it does not establish the intended workload's
bottleneck. Previous compatibility edits are local/uncommitted and not a solution
to #2. No additional renderer edits or backend replacement during reinspection.

2026-12-10. User explicitly deferred #1. Read live
[#2](https://github.com/HiteshKishoreDas/own_package/issues/2), created 2022-10-25:
"Creating a single snapshot of render takes a while. Make the snapshot creation
parallel." No comments add detail.

Traced `athena/render.py` -> `plot/plot_3d.py` (Matplotlib 3-D scatter rendering),
the serial `render_rotate_video` frame loop, and the newer
`plot/render_example.py` -> `plot/projection_render.py` path. The newer example
already calls the existing process-pool helper `plot/parallel.py:parallelise`
across frames; this does not parallelize work within one frame. The projection
path also contains per-point Python loops. These are different performance
targets; no speedup claimed or measured.

User confirmed the single-image interpretation. Used shit-coder style: minimal
edits to existing functions, no classes or new renderer abstraction.

Reproduced the old scatter renderer failing on modern Matplotlib's removed
`cm.get_cmap` API. Changed shared color helpers to `colormaps.get_cmap` and
scatter pane settings from `w_xaxis`/siblings to `xaxis`/siblings. Removed the
redundant scatter cmap argument (colors already supplied as RGBA). A regression
failed before this repair, then passed; it checks unchanged assigned points and
colors on an asymmetric array and saves a real PNG in memory. No visual QA or
scientific validation claimed. Full suite: eight tests pass on Python 3.14.

Headless synthetic timing, random seed 2, one scatter layer, point size 2,
100-DPI PNG to memory, three unprofiled trials, median seconds:

| Input grid | Figure preparation | PNG draw/save |
| --- | ---: | ---: |
| 32 cubed | 0.0116 | 0.2689 |
| 64 cubed | 0.0268 | 1.2679 |

An earlier cProfile run likewise placed the main cost in Matplotlib drawing.
Its baseline used temporary in-process adapters for the removed APIs, without
source edits; those adapters are not needed after the compatibility repair.
These measurements do not establish a speedup or predict production throughput.
No parallelization implemented: pooling array preparation would leave the main
drawing bottleneck. Asked whether the Matplotlib appearance must be preserved
or a different renderer is acceptable before selecting the next implementation.
Issue #2 remains open. No jobs launched, no commits/pushes for this repair.
Prior reader edits preserved. The voxel renderer is not qualified by this check.

## GitHub task #1 — skipped at the user's request

2026-12-10. Read the live
[#1 issue](https://github.com/HiteshKishoreDas/own_package/issues/1): move existing
`create_job_script.py` and `create_input.py` into the package, adapting functions
to accept a dictionary. No comments or additional specification are present.

Neither filename was found in this checkout, all local Git project filenames
(including ignored files), available repository history, or GitHub code search
scoped to HiteshKishoreDas. GitHub search absence is not proof that no copy exists.
The checked-in shell scripts include both Slurm and SGE jobs, not generators.
Asked the user which folder/repository/cluster contains the originals. Do not
invent a scheduler API, choose a simulation input format, or submit any jobs.
No implementation started; no issue closed. Existing reader changes preserved.

## Scope correction — 2026-12-10

The user meant the repository's GitHub issues, not the inspection findings below.
This file records local findings only; its numbers are NOT GitHub issue numbers.
Stop advancing this local list. The actual open GitHub issues fetched today are
[#1](https://github.com/HiteshKishoreDas/own_package/issues/1),
[#2](https://github.com/HiteshKishoreDas/own_package/issues/2), and
[#4–#10](https://github.com/HiteshKishoreDas/own_package/issues).
Use the live GitHub issue body as the task specification going forward. Preserve
the existing committed LIC fix and uncommitted reader edits; do not silently
discard them or treat them as completion of a GitHub issue.

Work through one focused issue at a time. No dbfplot integration yet. The published
0.1.0 tag/assets stay unchanged; these are development fixes, not a new release.

## 1. Optional LIC blocks ordinary image plots — committed

2026-12-10. Used the repository's shit-coder skill: direct function-level change,
existing names/return contracts, no new abstraction or scientific changes.

- Traced every LIC import/call and the image-helper callers. Only
  `plot_line_integral_convolution` uses LIC.
- Regression first: importing `plot_2d_image` with LIC unavailable failed at the
  eager module import. That direct traceback made broader hypothesis/profiling
  phases unnecessary.
- Moved the import to the LIC function before any figure creation. Missing LIC
  now gives an actionable error; failures in LIC's own dependencies propagate.
- Check ordinary slice/projection data against the input slice/sum, exercise a
  streamline plot, and ensure missing LIC does not create a stray figure.
- Run: `MPLBACKEND=Agg python -m pytest tests/plot/test_image.py -q`.
- The regression failed before the fix and passed afterward. Full suite: six
  tests pass with the disposable release Python 3.14 environment. The streamline
  check uses a nonzero arrow size; the existing zero-size default triggers a
  Matplotlib warning and is left unchanged by this import-only fix.

This fixes import coupling, NOT LIC installation on Python 3.14. The real LIC
backend remains untested; its dependency compatibility is still open. No fallback
algorithm, replacement dependency, or incorrect placeholder LIC output added.

Committed as `2bab7a1`; not pushed.

## 2. Reader field-selection predicates — fixed locally

2026-12-10. Traced all reader callers and all active always-truthy field
predicates. Reproduced a density-only request failing on missing coordinates.
Corrected membership checks in Athena, the combined reader, and AREPO without
changing formulas, units, metadata keys, flags, or existing AREPO dependency
fields. The standalone PLUTO reader already used explicit membership checks.

Regression: `MPLBACKEND=Agg python -m pytest tests/test_reader_fields.py -q`.
Uses real extraction functions with small in-memory backend data and mocked
file loading, not actual simulation files. Checks single/empty field requests,
temperature values, all-fields behavior, magnetic/tracer flags, and separate
ordinary/multiphase temperature outputs. Full suite: seven tests pass on Python
3.14; diff whitespace check passes. No live yt/PLUTO dataset qualification.

The combined reader's separate Athena dispatch fall-through remains untouched;
it is a local finding, not the active GitHub task. Its yt/PLUTO paths and the dedicated Athena readers are covered
here; combined-Athena field selection awaits the dispatch fix.

## Remaining known issues — not fixed

1. LIC dependency compatibility (especially Python 3.14).
2. Combined reader dispatch falls through for the Athena backend.
3. AREPO standalone `prs_mf` request does not select its density dependency.
4. Clump wrapper ignores its `above_cut` argument.
5. Rust experimental renderer writes density into its pressure output.
6. Broader import-path fragility and hardcoded experiment paths.

This is the known reconnaissance list, not an exhaustive correctness audit.
