# Concrete idioms and evidence

## What is authoritative

The main skill combines Hitesh's explicit interview answers, his correction
about the history class, and his request to incorporate the full-corpus
findings. Historical patterns are defaults, not authority to override his
current preferences. The snippets below illustrate those patterns; they are
new examples, not quotations or validated scientific routines.

## Assemble a calculation in physical steps

```python
rho_exp = -1 / 3
L_exp = -2 / 3
dedt_exp = 1 / 3

v_turb = rho**rho_exp * L_box**L_exp * dedt**dedt_exp
v_turb *= prop_const
```

Here `rho` is density, `L_box` the box size, `dedt` the energy-injection rate,
and `prop_const` the calibrated proportionality constant for the chosen unit
system. Exponents have visible names because they identify physical scaling.
Do not add named exponents to every trivial power.

Evidence: [v_turb.py](../../../utils/v_turb.py) and
[Q_theory.py](../../../athena/figure_scripts/Q_theory.py).
A short relation can remain one expression, as in the MHD `tgrow.py` example.

## Explicit components can be clearer than a generalized reduction

```python
v2 = vel[0]**2
v2 += vel[1]**2
v2 += vel[2]**2
v_mag = np.sqrt(v2)
```

Assumes `vel` contains three same-shaped velocity-component arrays. This keeps
component contributions visible without a factory or tensor wrapper. Use a
loop for genuinely variable dimensions; do not force three-component expansion
onto every array operation.

Evidence: [array_operations.py](../../../data_analysis/array_operations.py),
[turbulence.py](../../../data_analysis/turbulence.py) and MHD magnetic/turbulent
profile workers. Simple comprehensions also occur; expansion is not a ban on
NumPy or comprehensions.

## Build a transparent working dictionary

```python
save_dict = {}
save_dict['time'] = []
save_dict['cold_gas'] = []

for out_dict in snap_list:
    cold_cond = out_dict['T'] < T_cut
    cold_gas = np.sum(out_dict['rho'][cold_cond]) * dvol

    save_dict['time'].append(out_dict['time'])
    save_dict['cold_gas'].append(cold_gas)

save_dict['cold_gas'] = np.array(save_dict['cold_gas'])
```

Assumes `snap_list` contains snapshot dictionaries, `T`/`rho` have matching
shapes, `T_cut` is a temperature threshold, and `dvol` is a uniform cell volume.
For nonuniform cells the per-cell volume belongs inside the sum. This fragment
illustrates collection; it does not prescribe a new loader or persistence API.

Evidence: [snapshot_analysis.py](../../../pluto/snapshot_analysis.py), MHD
`cold_gas.py`, `Q_dict_save.py`, `vturb_dict_save.py`, and `sim_dict.py`.
The string quoting shown is illustrative, not a confirmed universal preference.

## Readable optimized array work

```python
# Remove the plane-averaged flow; restore the two reduced axes for broadcasting.
v_prof = np.average(vel[0], weights=rho, axis=(1, 2))
v_turb = vel[0] - v_prof[:, np.newaxis, np.newaxis]
```

Assumes a three-dimensional velocity component and density weights with a
nonzero weight sum in every reduced plane. The comment explains the reduction
and shape convention, not merely that an average is calculated.

Evidence: [turbulence.py](../../../data_analysis/turbulence.py) and MHD
`analysis/analysis_scripts/parallel/vturb_mix_layer_parallel.py`.

## Source map and provenance

Full source reading on 2026-12-09 covered both `own_package` and
`MHD_multiphase_turbulence`: Python, shell, Rust, notebook cells, Quarto,
backups and bundled readers. Saved numerical dumps, generated media and caches
were inventoried, not used as code-style evidence. The corpus is mostly Python;
there is no equivalent basis for claiming a learned personal C++ style.

Other useful source anchors:

- [plot_2d_image.py](../../../plot/plot_2d_image.py): direct array selection,
  concrete keywords, caller-provided figures/axes, plotting dictionaries.
- [plot_3d.py](../../../plot/plot_3d.py): alpha callbacks and explicit layers.
- [clump_analysis.py](../../../data_analysis/clump_analysis.py): substantial
  domain calculations, diagnostic branches, sampling/runtime knobs.
- MHD `analysis/figure_scripts/mixing_layer/for_paper/`: panel assembly using
  imported/local scientific plot functions.
- MHD `analysis/figure_scripts/mixing_layer/mixing_theory/`: named source
  terms, direct loops and a separate timestep driver.
- MHD `analysis/figure_scripts/turb_box/los_spectra_fit.py`: scientific model
  fitting and transparent parameter outputs.
- MHD `vturb_mix_layer_parallel.py` and its `_cleaned.py` sibling: similar
  calculation with different formatting. Do not mistake this for a settled
  preference for either formatter style.

Local source paths are evidence, not dependencies required to use this skill.

Separate authorship from presence in a repo:

- Athena visualization and pyPLUTO are bundled external code.
- [velocity.py](../../../data_analysis/velocity.py) and
  [legend.py](../../../plot/legend.py) credit Max; the weighted-percentile
  helpers credit an external source.
- [isochoric_collapse.py](../../../pluto/isochoric_collapse.py) credits Prateek.
- Installed agent skills, formatter output and this agent-written skill are
  not independent samples of Hitesh's original writing.
- Exact duplicated files across repos count once as style evidence. Header
  credits were inspected; Git blame/authorship history was not verified.
- dbfplot is explicitly excluded. The earlier remote Athena fork source was
  not retrieved; the user selected the local MHD repository instead.

The class in [history.py](../../../athena/history.py) is explicitly identified
by Hitesh as technical debt used only as a data holder. This is not a reason
to generate OOP, nor a request to replace it with an actual `@dataclass`.

## Confirmed blind-test feedback

In the first blind comparison, Hitesh preferred the skill-guided RMS function
over a compact comprehension/zip implementation. His reason was the visible
separation of initialization at the top, calculations in the middle and output
framing at the end. He attributes this reading preference to learning C++98.
This confirms phased organization, not a blanket ban on comprehensions or an
endorsement of every line in that candidate. One preference judgment does not
establish indistinguishability, numerical validation or personal C++ style.

In the second comparison, A was independently skill-generated from a behavior
specification and B was the original `peak_recog_seq` from the repository.
Hitesh guessed A was his and preferred A: `N_row`/`N_col` make roles clear,
cleaner typesetting helps, flatter conditions reduce nesting, and each line
should do only one or two conceptual jobs. Both versions had two loops; the
reduction was in conditional nesting, not the number of loops. Prioritize
these explicit current preferences over literal imitation of older code.

Example idioms supported by that feedback:

```python
N_row, N_col = clump_arr.shape

if not inp_arr[i, j]:
    continue

clump_cut = clump_arr[i - 1:i + 2, j - 1:j + 2]
peak_cut = peak_arr[i - 1:i + 2, j - 1:j + 2]
```

The guard and slices are a loop-body fragment, not a standalone program.
In the third comparison (`radius_grid`), A was the original and B was generated.
Hitesh preferred A for its simpler NumPy operations; the generated axis-building
and squared-radius accumulator loops made the calculation look more complicated.
A simple comprehension followed by an array reduction is welcome without a
performance justification. Do not interpret phased organization as requiring
manual loops or maximal expansion.

In the fourth comparison (`create_color`), A was generated and B was the original.
Hitesh preferred A because each line's purpose was clear and initialization was
cleanly separate. Together these judgments favor simple array operations inside
visible calculation stages, not uniformly compact or uniformly expanded code.
He supplied preferences, not authorship guesses, for these two comparisons.

These comparisons do not prove broad authorship indistinguishability.

On reviewing the larger snapshot script, Hitesh requested one- or two-line
function-purpose docstrings and short main-block section comments, such as
"Loop over snapshots" and "Plot the statistics". These aid navigation rather
than narrating individual assignments.

## Choices still not established

No universal quote/formatter preference, no mandatory type-annotation or
detailed docstring template, no universal missing-data/empty-bin policy, and no confirmed
requirement to keep commented experiment alternatives in newly written code.
The reuse thresholds are confirmed; counting source sites rather than runtime
calls is an explicit working interpretation. Ask focused questions only when
an unresolved choice materially affects the task; do not restart the interview.

Known bugs, stale helper/caller contracts, mutable-default errors, unfinished
experiments and path hacks are not things to recreate for stylistic fidelity.
