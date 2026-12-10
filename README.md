# own_package
Python package with all the code that I frequently use.

To start using the package, run `pip install -e .` in the cloned repository.

Then you can access the scripts as usual, for example `import own_package.plot.plot_2d_image as p2i`.

Then you can use the function as `p2i.plot_streamline()`.

NOTE: Scipy sometimes doesn't get installed with conda. Install it in the environment using pip instead!

## Release 0.1.0

This is the existing scientific toolbox baseline, before any dbfplot integration.
Download the wheel or source distribution from the
[GitHub release](https://github.com/HiteshKishoreDas/own_package/releases/tag/v0.1.0).

Core dependencies install automatically. For image plotting (including LIC),
install `pip install 'own-package[plot] @ git+https://github.com/HiteshKishoreDas/own_package.git@v0.1.0'`.
Other extras are `athena`, `pluto`, `data_analysis`, and `test`; their dependencies
are separate from the core install. Some experiment scripts require additional
tools or local simulation data. The structure-tensor fork is not bundled.

The legacy LIC dependency does not resolve on the tested Python 3.14 environment;
extras containing `lic` are not verified there. In release 0.1.0, the image-plotting
module imports LIC at module load, so its slice/projection helpers also require it.
In the development checkout, LIC is loaded only by `plot_line_integral_convolution`;
slices, projections and streamlines work with the core dependencies alone.
See [issue progress](ISSUES.md).

Version 0.1.0 is a research-code baseline, not certification of every scientific
routine. Existing reader-selection bugs, path-dependent imports, hardcoded
experiment paths, and limited test coverage remain. See [release notes](RELEASE.md).
