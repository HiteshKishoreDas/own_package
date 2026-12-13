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

## Job and input templates

[athena/run_files.py](../own_package/athena/run_files.py) adapts the earlier
parameter-scan generators into dictionary-driven functions:

- `jobscript_new(params, template, output)` creates a job script.
- `input_new(params, template, output)` creates an Athena input file. Optional
  `B_flag=False` or `0` forces `B_X`, `B_Y`, `B_Z` to `0.0`, as in the original.
  Otherwise magnetic values must be provided if the template requests them.
- `write_template(params, template, output)` is the common literal tag writer.

Dictionary keys match the case-sensitive names inside `!!NAME!!`. Job tags from
the original include `JOB_NAME`, `QUEUE`, `NODES`, `NTASKS_PER_NODE`, `TIME_LIMIT`,
`TIME_LIMIT_RST`, `WORK_DIR`, and `INPUT_FILE`. Input tags include output intervals,
`TLIM`, grid/mesh dimensions, domain bounds, driving/cloud/composition settings,
temperature bounds, and `B_X`/`B_Y`/`B_Z`. Only tags actually present in the caller's
template are required, so new tags need no new replacement branch.

Values are already selected for one run. The functions no longer import
`para_scan`, calculate physical parameters, index global scan arrays, or invent
run-folder names. Keep those choices in the calling analysis/scan code. Values
are substituted with `str` literally, without shell quoting, expression evaluation,
or recursive tag expansion; design templates with appropriate quoting and valid
Athena syntax. `None`, missing values and unresolved tags fail before file creation.

The output parent directory must exist. Existing files raise `FileExistsError`
rather than being overwritten. Source templates/settings are not modified; the
returned value is the output `Path`. The helper does not copy whole run folders,
change directories, compile binaries, source module scripts, invoke a scheduler,
or run the generated commands. Cluster templates and scan-specific private
configuration are not bundled; supply the templates appropriate to your system.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from own_package.athena.run_files import jobscript_new

with TemporaryDirectory() as folder:
    folder = Path(folder)
    template = folder / "job_template.sh"
    template.write_text("#!/bin/sh\n# !!JOB_NAME!!\necho '!!INPUT_FILE!!'\n")
    values = {"JOB_NAME": "demo", "INPUT_FILE": "athinput.demo.turb"}
    output = jobscript_new(values, template, folder / "job.sh")
    assert "echo 'athinput.demo.turb'" in output.read_text()
```

[Generator checks](../tests/athena/test_run_files.py) cover the original job-tag
set, literal shell variables, selected values, magnetic fields, missing tags,
source settings preservation and no-clobber behavior. `bash -n` checks generated
shell syntax without executing it. No production Athena input/cluster submission
qualification is implied by these checks.

## Checks and evidence

Run tests from the repository root with `MPLBACKEND=Agg python -m pytest tests -q`.
The Athena/PLUTO placeholder tests do not load real simulation files. Reader
regressions mock backend file loading; projection tests compare against old loop
rules; a PNG render check verifies assigned coordinates/colors and file creation.
None of these alone establishes scientific correctness on a production dataset.

See [release notes](../RELEASE.md) for 0.1.0 validation and
[ISSUES.md](../ISSUES.md) for later committed versus uncommitted work.
