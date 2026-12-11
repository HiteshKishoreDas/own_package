"""Shared Athena/yt/PLUTO extraction with lazy, cached field calculations."""

from importlib import import_module
import os
import numpy as np

from own_package.utils import units as un


def get_array(fn=None, N=None, dir_name=None, fields=None, dim=None,
              method="athena", MHD_flag=False, trc_flag=False, trc_N=1,
              user_var_N=1, field_fns=None, units=None, nlast_flag=True):
    """Read selected fields; custom field_fns receive a cached get(field) callback.
    Array order stays backend-native; units defaults to utils.units.
    """
    out_dict = {}
    field_dict = {}
    units = un if units is None else units
    fields = ["all"] if fields is None else fields
    fields = [fields] if isinstance(fields, str) else list(fields)
    fields = ["user_out_var" if f == "user_var" else f for f in fields]

    if method not in ("athena", "yt", "pluto"):
        raise ValueError("method must be 'athena', 'yt' or 'pluto'")
    if method in ("athena", "yt") and fn is None:
        raise ValueError(f"fn is required for method '{method}'")
    if method == "pluto":
        if N is None or dir_name is None:
            raise ValueError("N and dir_name are required for method 'pluto'")
        dim = 3 if dim is None else dim
        if not isinstance(dim, (int, np.integer)) or isinstance(dim, bool) or dim not in (1, 2, 3):
            raise ValueError("PLUTO dim must be 1, 2 or 3")
        # The bundled reader concatenates filenames onto its directory argument.
        dir_name = os.path.join(os.fspath(dir_name), "")

    if method == "athena":
        ar = import_module("own_package.athena.athena_vis_code.athena_read")
        ds = ar.athdf(fn)
        out_dict["time"] = ds["Time"]
        field_dict["rho"] = lambda get: ds["rho"]
        field_dict["prs"] = lambda get: ds["press"]
        field_dict["coord"] = lambda get: [ds[f"x{i}v"] for i in range(1, 4)]
        field_dict["vel"] = lambda get: [ds[f"vel{i}"] for i in range(1, 4)]
        field_dict["B"] = lambda get: [ds[f"Bcc{i}"] for i in range(1, 4)]
        field_dict["trc"] = lambda get: [ds[f"r{i}"] for i in range(trc_N)]
        field_dict["user_out_var"] = lambda get: [ds[f"user_out_var{i}"] for i in range(user_var_N)]
    elif method == "yt":
        yt = import_module("yt")
        ds = yt.load(fn)
        grid = ds.covering_grid(level=0, left_edge=[0, 0, 0], dims=ds.domain_dimensions)
        out_dict["time"] = ds.current_time
        field_dict["rho"] = lambda get: np.array(grid["density"])
        field_dict["prs"] = lambda get: np.array(grid["press"])
        field_dict["coord"] = lambda get: [np.array(grid[("gas", name)]) for name in ("x", "y", "z")]
        field_dict["vel"] = lambda get: [np.array(grid[f"vel{i}"]) for i in range(1, 4)]
        field_dict["B"] = lambda get: [np.array(grid[f"Bcc{i}"]) for i in range(1, 4)]
        field_dict["user_out_var"] = lambda get: np.array(grid["user_out_var"])
    else:
        pp = import_module("own_package.pluto.pyPLUTO")
        ds = pp.pload.pload(N, w_dir=dir_name)
        out_dict["time"] = ds.SimTime
        if nlast_flag:
            out_dict["nlast"] = pp.nlast_info(w_dir=dir_name).get("nlast")
        field_dict["rho"] = lambda get: ds.rho
        field_dict["prs"] = lambda get: ds.prs
        field_dict["coord"] = lambda get: [getattr(ds, f"x{i}") for i in range(1, dim + 1)]
        field_dict["dx"] = lambda get: [getattr(ds, f"dx{i}") for i in range(1, dim + 1)]
        field_dict["vel"] = lambda get: [getattr(ds, f"vx{i}") for i in range(1, dim + 1)]
        field_dict["B"] = lambda get: [getattr(ds, f"bx{i}") for i in range(1, dim + 1)]
        field_dict["trc"] = lambda get: [getattr(ds, f"trc{i}") for i in range(trc_N)]

    field_dict["T"] = lambda get: get("prs") / get("rho") * units.KELVIN * units.mu
    field_dict["temp"] = lambda get: get("T")
    field_dict["logT"] = lambda get: np.log10(get("T"))
    all_fields = ["coord", "rho", "prs", "T", "logT", "vel"]
    if MHD_flag:
        all_fields.append("B")
    if trc_flag and method != "yt":
        all_fields.append("trc")
    if field_fns:
        if any(not callable(fn) for fn in field_fns.values()):
            raise ValueError("field_fns values must be callable")
        if set(field_fns) & {"time", "nlast"}:
            raise ValueError("field_fns cannot override snapshot metadata")
        field_dict.update(field_fns)

    wanted = []
    for field in fields:
        wanted.extend(all_fields if field == "all" else [field])
    if method == "pluto" and "coord" in wanted:
        wanted.append("dx")
    cache = dict(out_dict)
    active = set()

    def get(field):
        """Resolve a field once; catch missing names and recursive dependencies."""
        if field in cache:
            return cache[field]
        if field not in field_dict:
            raise ValueError(f"Unknown field '{field}' for method '{method}'")
        if field == "B" and not MHD_flag:
            raise ValueError("B requires MHD_flag=True")
        if field == "trc" and not trc_flag:
            raise ValueError("trc requires trc_flag=True")
        if field in active:
            raise ValueError(f"Field dependency cycle at '{field}'")
        active.add(field)
        try:
            cache[field] = field_dict[field](get)
        finally:
            active.remove(field)
        return cache[field]

    for field in wanted:
        if field == "B" and not MHD_flag:
            continue
        if field == "trc" and not trc_flag:
            continue
        out_dict[field] = get(field)

    return out_dict
