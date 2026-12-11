"""Compatibility entry points backed by the shared field reader."""

from own_package.data_analysis.data_read import get_array as _get_array
from own_package.athena.athena_vis_code import athena_read as ar
from own_package.utils import units as un


def get_array_yt(fn, fields=["rho"], MHD_flag=False):
    """Read Athena fields through yt, preserving the legacy metadata convention."""
    out_dict = _get_array(fn=fn, fields=fields, method="yt", MHD_flag=MHD_flag)
    out_dict.pop("time")
    return out_dict


def get_array_uservar_yt(fn, MHD_flag=False):
    """Read the yt user-output array without adding snapshot metadata."""
    out_dict = _get_array(fn=fn, fields=["user_var"], method="yt", MHD_flag=MHD_flag)
    return {"user_out_var": out_dict["user_out_var"]}


def get_array_athena(fn, fields=["rho"], MHD_flag=False, trc_flag=False, trc_N=1):
    """Read Athena arrays through the common extractor, including snapshot time."""
    return _get_array(fn=fn, fields=fields, method="athena", MHD_flag=MHD_flag,
                      trc_flag=trc_flag, trc_N=trc_N)


def get_array_uservar_athena(fn, MHD_flag=False):
    """Keep the legacy single-array user-output return value."""
    out_dict = _get_array(fn=fn, fields=["user_var"], method="athena", MHD_flag=MHD_flag)
    return {"user_out_var": out_dict["user_out_var"][0]}
