import importlib.util
from pathlib import Path
import sys
from types import SimpleNamespace

import numpy as np
import own_package


def test_reader_fields(monkeypatch):
    """Exercise real reader selection against small in-memory backend data."""
    root = Path(own_package.__file__).resolve().parent
    rho_arr = np.array([2.0, 4.0])
    prs_arr = np.array([8.0, 12.0])
    grid = {"density": rho_arr, "press": prs_arr}
    ds = SimpleNamespace(
        domain_dimensions=(2, 1, 1), current_time=1.0,
        covering_grid=lambda **kwargs: grid,
    )
    yt = SimpleNamespace(load=lambda fn: ds)
    pload = SimpleNamespace(pload=lambda *args, **kwargs: SimpleNamespace(
        SimTime=1.0, rho=rho_arr, prs=prs_arr))
    pluto = SimpleNamespace(pload=pload, nlast_info=lambda **kwargs: {"nlast": 0})
    monkeypatch.setitem(sys.modules, "yt", yt)
    monkeypatch.setitem(sys.modules, "pyPLUTO", pluto)
    monkeypatch.setitem(sys.modules, "pyPLUTO.pload", pload)
    monkeypatch.setitem(sys.modules, "own_package.pluto.pyPLUTO", pluto)
    monkeypatch.setattr(sys, "path", sys.path.copy())

    read_dict = {}
    for name in ("athena", "data_analysis", "arepo"):
        spec = importlib.util.spec_from_file_location(name + "_reader", root / name / "data_read.py")
        reader = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(reader)
        read_dict[name] = reader

    athena = read_dict["athena"]
    mixed = read_dict["data_analysis"]
    arepo = read_dict["arepo"]
    raw = {"Time": 1.0, "rho": rho_arr, "press": prs_arr}
    monkeypatch.setattr(athena.ar, "athdf", lambda fn: raw)

    # Minimal data deliberately omits coordinates, velocity, magnetic fields and tracers.
    for read_fn, meta in (
        (lambda fields: athena.get_array_athena("unused", fields, True, True), {"time"}),
        (lambda fields: athena.get_array_yt("unused", fields, True), set()),
        (lambda fields: mixed.get_array(fn="unused", fields=fields, method="yt", MHD_flag=True), {"time"}),
        (lambda fields: mixed.get_array(N=0, dir_name="unused", dim=2, fields=fields, method="pluto", MHD_flag=True), {"time", "nlast"}),
    ):
        for field in ("rho", "prs", "T", "logT"):
            out_dict = read_fn([field])
            assert set(out_dict) == meta | {field}
            ref_dict = {"rho": rho_arr, "prs": prs_arr}
            T_arr = prs_arr / rho_arr * athena.un.KELVIN * athena.un.mu
            ref_dict["T"] = T_arr
            ref_dict["logT"] = np.log10(T_arr)
            np.testing.assert_allclose(out_dict[field], ref_dict[field])
        assert set(read_fn([])) == meta

    # Keep the explicit all-fields and magnetic/tracer flags working.
    raw["r0"] = rho_arr
    for i in range(1, 4):
        raw[f"x{i}v"] = np.arange(2)
        raw[f"vel{i}"] = np.ones(2)
        raw[f"Bcc{i}"] = np.ones(2)
        grid[("gas", "xyz"[i - 1])] = raw[f"x{i}v"]
        grid[f"vel{i}"] = raw[f"vel{i}"]
        grid[f"Bcc{i}"] = raw[f"Bcc{i}"]

    all_keys = {"coord", "rho", "prs", "T", "logT", "vel", "B"}
    out_dict = athena.get_array_athena("unused", ["all"], True, True)
    assert set(out_dict) == all_keys | {"time", "trc"}
    assert set(athena.get_array_yt("unused", ["all"], True)) == all_keys
    assert set(mixed.get_array(fn="unused", fields=["all"], method="yt", MHD_flag=True)) == all_keys | {"time"}
    out_dict = athena.get_array_athena("unused", ["B", "trc"])
    assert set(out_dict) == {"time"}
    out_dict = athena.get_array_athena("unused", ["B", "trc"], True, True)
    assert set(out_dict) == {"time", "B", "trc"}

    gas = {("PartType0", "Density"): rho_arr,
           ("PartType0", "InternalEnergy"): prs_arr / rho_arr / (arepo.un.g - 1),
           ("PartType0", "mfDensity"): rho_arr,
           ("PartType0", "mfInternalEnergy"): prs_arr / rho_arr / (arepo.un.g - 1)}
    for suffix in ("", "_mf"):
        for field in ("T", "logT"):
            out_dict = arepo.extraction_fn(gas, [field + suffix], False)
            other = "logT" if field == "T" else "T"
            assert other + suffix not in out_dict
            ref_arr = T_arr if field == "T" else np.log10(T_arr)
            np.testing.assert_allclose(out_dict[field + suffix], ref_arr)
