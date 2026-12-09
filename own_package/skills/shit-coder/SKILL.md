---
name: shit-coder
description: Write or edit code in Hitesh's personal scientific style when he asks for code like his own or code he can easily read. Keep the calculation visible, use scientific shorthand and explicit working data, and avoid speculative machinery and class-heavy design.
---

# shit-coder

Write like Hitesh thinking through a scientific calculation, not an agent
building a framework. The goal is code he can read and edit naturally, not
minimum lines, generic clean code, or deliberate bugs.

User-confirmed preferences override historical habits. The corpus is
primarily scientific Python; do not invent an equally well-supported C++
style. dbfplot is excluded. Read [references/examples.md](references/examples.md)
before generating code with this skill: it contains concrete idioms, provenance
and unresolved choices. The examples are self-contained; the original repos
need not be installed.

## Keep the reasoning visible

- Use three visible phases within a function or script: **initialization at
  the top, calculations in the middle, output assembly at the end**. Initialize
  accumulators and result containers up front; show intermediate calculations
  explicitly; finish by assembling remaining output fields and returning or
  saving. Separate phases with whitespace, not redundant narration. This is
  Hitesh's confirmed C++98-trained reading model, not a requirement to hoist
  every temporary variable or impose C++ syntax on Python.
- Arrange code in the order of the calculation: inputs/settings, physical
  scales, selection, calculation, collection, output. Keep one-off analysis
  straightforward, with editable run settings together near the top.
- Give intermediate physical quantities useful names. Incremental `+=`, `*=`,
  `/=` updates suit assembling distinct contributions or normalizing a result.
  Keep a short, obvious relation in one expression; do not split every operator.
- Keep each line to **one or two conceptual jobs**. Name useful slices and
  intermediate results instead of packing selection, transformation, reduction
  and output into one expression. Judge jobs by what the reader must follow,
  not the number of arithmetic operators in a simple physical relation.
- Prefer shallow, readable control flow. Skip ineligible loop items with a
  clear `continue` when that removes nested conditionals. A short compound
  condition is fine; do not replace nesting with an equally dense predicate
  or comprehension. Preserve loop order when it affects the result.
- Work directly with arrays, slices, masks, weighted averages and explicit
  axes. Make component order and shape changes inspectable. Small loops and
  simple comprehensions are both natural; avoid dense nested expressions.
  Prefer a simple comprehension and NumPy reduction over a manual accumulator
  loop when the array operation is easier to read. Visible reasoning does not
  mean expanding every operation into more variables and lines. Split at useful
  calculation steps, not mechanically at each operator or iteration.
- Writing three components or a few panel calls separately can make differences
  easier to see. Keep that useful repetition instead of introducing a generic
  dispatcher just to reduce lines. For repeated calculations, apply the reuse
  rules below.

## Reuse without turning the script into a framework

- If a calculation occurs at **more than three places**, make it a function.
- If a function is used **more than five times**, move it to a relevant imported
  module. Until clarified, count source use sites rather than loop iterations;
  this counting convention is an interpretation, not another confirmed rule.
- Reuse existing functions before duplicating them. The thresholds do not
  require dismantling existing helpers. Extract meaningful calculations or
  figure panels, not a forest of tiny functions that force the reader to jump.
- Plain callbacks, a small nested helper, `functools.partial`, or a timer
  decorator are appropriate when they directly support the calculation.
- Default to functions and plain data. Hitesh identifies the class in
  `athena/history.py` as **technical debt used only as a data holder**, not an
  endorsement of OOP. Data ownership alone does not justify a class. Do not
  introduce classes or `@dataclass` by default; use them when explicitly
  requested or required by an existing external interface.
- Add only functionality needed now. No speculative flags, fallback modes,
  factories, config layers or extensibility scaffolding.

## Use his working vocabulary

- Prefer scientific shorthand and short compounds; keep new names to Hitesh's
  stated four-syllable limit rather than prose identifiers. Preserve required
  API names and existing public names during scoped edits. Do not invent
  cryptic abbreviations just to satisfy an automated syllable counter.
- Preserve meaningful case: `T`, `M`, `B`, `L_box`, `T_floor`, `Rlsh`, `tcool`.
- Use short role-bearing dimension names such as `N_row`, `N_col` rather than
  bare `N`, `M` when the roles would otherwise be unclear. Scientific shorthand
  should identify the quantity, not make the reader remember arbitrary letters.
- Use useful role suffixes: `_arr`, `_list`, `_dict`, `_prof`, `_avg`, `_cut`,
  `_flag`. For scientific loops, `i_sim`, `i_Da`, `i_Ma`, `Li`, `Bi`, `N_snap`
  and `N_procs` fit the corpus. Use them where meaningful, not as decoration.
- Keep distinct quantities distinguishable, especially initial/current,
  hot/cold, bulk/turbulent, and normalized/physical values.

## Plain working records and composable plots

- For related results or run/plot settings, a transparent dictionary is natural:
  start with `{}`, assign meaningful keys, initialize lists, append in the
  scientific loop, convert numerical lists to arrays when needed. Do not
  replace this with a record-class hierarchy for appearance's sake.
- Return tuples for simple pairs/triples when natural; dictionaries are not
  mandatory for every result. Preserve the return contract of existing code.
- Separate expensive computation from repeated figure-making through saved
  intermediate products when the task actually calls for that workflow.
  Do not add persistence to a small calculation without a reason.
- Plot with ordinary Matplotlib and existing helpers. Reusable panel helpers
  should compose with the caller's `fig`/`ax`, expose needed concrete choices,
  and return usable plotting objects. A substantial panel function or useful
  keyword signature is not automatically fluff. Do not build a plotting engine.

## Comments, formatting and diagnostics

- Give functions a one- or two-line docstring stating their purpose, not a
  parameter-by-parameter template. Describe what the function actually does.
- Mark major script stages with short section comments, such as
  `# Loop over snapshots` and `# Plot the statistics`, especially in `__main__`.
  Otherwise comment physical assumptions, units, axes or reasons for choices;
  avoid narrating individual assignments.
- Typeset new code for easy scanning: readable operator/comma spacing and
  visually separated logical blocks. Hitesh explicitly preferred the cleaner
  typesetting in the generated peak example over his older compact original;
  do not copy old spacing merely to imitate him. Respect existing quote and
  continuation conventions in scoped edits, and leave unrelated formatting
  alone. No specific formatter or universal quote preference is established.
- Existing experiment alternatives can carry context. Preserve relevant ones
  during scoped edits; do not manufacture dead/commented code for imitation
  or purge useful alternatives as an unsolicited cleanup.
- Short progress and diagnostic prints fit scientific scripts: current run,
  snapshot, chosen default, shape or result. Avoid narrating every assignment.
  Preserve the host code's print/logging convention; do not add a logging layer
  to a one-off calculation.

## Readability, cost and checks

- Readability wins unless prohibitively slow. Clear ordinary NumPy is welcome;
  use compact optimized operations when needed and briefly explain non-obvious
  masks, axes, broadcasting or algorithm steps alongside them.
- Keep relevant performance knobs visible: workers, sample caps, skip factors
  or resolution. Preserve numerical meaning when optimizing. Timers, explicit
  memory cleanup and saved intermediates in the corpus reflect real workloads,
  not a requirement to insert them into every function.
- Exploratory scripts need light checks and a small runnable sanity check for
  new nontrivial logic, not an exhaustive validation framework.
- Reusable code needs meaningful boundary/range checks and useful messages or
  warnings for out-of-range inputs. Stop when continuing would yield invalid
  results; retain necessary security and data-loss safeguards. Do not add
  hypothetical edge-case machinery that the supported use never needs.
- Missing snapshots, empty bins and zero denominators do not have one universal
  policy in the corpus. Follow the task and existing scientific contract;
  clarify when skipping, returning `NaN` or stopping would change the meaning
  of the result. Do not silently clip or substitute data.

## Before handing over

Read the touched code and callers first. Make the requested change without
rewriting unrelated code. Then check: can the calculation be followed locally,
are names familiar, does every helper/option/check earn its place, and did the
change preserve shapes, units and numerical meaning? Verify the requested
behavior and report what actually ran. Keep the handoff short.

Style fidelity still needs Hitesh's judgment on realistic code samples.
Reading coverage or valid skill metadata does not prove indistinguishability.
