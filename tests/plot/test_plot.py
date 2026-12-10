import numpy as np

from own_package.plot import plot_histogram as ph


def test_1d_hist_calc():

    test_arr = np.ones(100)

    hst = ph.calc_histogram_1d(test_arr)

    assert np.sum(hst[0]) == 100
