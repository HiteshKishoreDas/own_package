"""PLUTO compatibility entry point using the common field extractor."""

from own_package.data_analysis.data_read import get_array as _get_array
from own_package.pluto import units as un


def get_array(N, dir_name, fields, dim=2, MHD_flag=False, nlast_flag=True):
    """Preserve PLUTO arguments, temp/dx fields, and its explicit unit convention."""
    return _get_array(N=N, dir_name=dir_name, fields=fields, dim=dim,
                      method="pluto", MHD_flag=MHD_flag, nlast_flag=nlast_flag,
                      units=un)
