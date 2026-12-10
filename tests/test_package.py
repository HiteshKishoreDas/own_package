from importlib.resources import files

import own_package


def test_release_version_and_resources():
    assert own_package.get_version() == own_package.__version__ == "0.1.0"
    root = files("own_package")
    for path in ("cooling/CT_WSS09.dat", "cooling/power_law_fit_Z_1.0.txt",
                 "plot/style_lib/plot_style.mplstyle"):
        assert root.joinpath(path).is_file(), path
