from types import SimpleNamespace
import sys

import numpy as np
import pytest

from own_package.data_analysis import data_read as dr


def fake_backend(monkeypatch, method):
    """Provide small backend snapshots; only file loading is replaced."""
    rho = np.array([2.0, 4.0])
    prs = np.array([8.0, 12.0])
    raw = {"Time": 1.5, "rho": rho, "press": prs, "density": rho,
           "user_out_var0": rho + 1, "user_out_var": rho + 1, "r0": rho / 10}
    data = {"SimTime": 1.5, "rho": rho, "prs": prs, "trc0": rho / 10}
    for i in range(1, 4):
        raw[f"x{i}v"] = np.arange(2)
        raw[("gas", "xyz"[i - 1])] = np.arange(2)
        raw[f"vel{i}"] = rho * i
        raw[f"Bcc{i}"] = prs * i
        data[f"x{i}"] = np.arange(2)
        data[f"dx{i}"] = np.ones(2)
        data[f"vx{i}"] = rho * i
        data[f"bx{i}"] = prs * i

    if method == "athena":
        from own_package.athena.athena_vis_code import athena_read
        monkeypatch.setattr(athena_read, "athdf", lambda fn: raw)
    elif method == "yt":
        ds = SimpleNamespace(current_time=1.5, domain_dimensions=(2, 1, 1),
                             covering_grid=lambda **kwargs: raw)
        monkeypatch.setitem(sys.modules, "yt", SimpleNamespace(load=lambda fn: ds))
    else:
        pp = SimpleNamespace(pload=SimpleNamespace(pload=lambda *a, **k: SimpleNamespace(**data)),
                             nlast_info=lambda **kwargs: {"nlast": 7})
        monkeypatch.setitem(sys.modules, "own_package.pluto.pyPLUTO", pp)
    return raw, data


@pytest.mark.parametrize("method", ["athena", "yt", "pluto"])
def test_unified_fields(monkeypatch, method):
    """One entry point preserves native values, narrow selection, and derived fields."""
    raw, data = fake_backend(monkeypatch, method)
    args = dict(fn="unused", N=0, dir_name="unused", dim=2, method=method)
    meta = {"time", "nlast"} if method == "pluto" else {"time"}
    for field in ("rho", "prs", "T", "logT", "temp", "vel"):
        out = dr.get_array(fields=[field], **args)
        assert set(out) == meta | {field}
        if field in ("T", "temp", "logT"):
            ref = raw["press"] / raw["rho"] * dr.un.KELVIN * dr.un.mu
            if field == "logT":
                ref = np.log10(ref)
            np.testing.assert_allclose(out[field], ref)

    out = dr.get_array(fields=["all"], MHD_flag=True,
                       field_fns={"unused": lambda get: pytest.fail("custom field ran without a request")}, **args)
    assert {"rho", "prs", "coord", "vel", "T", "logT", "B"} <= set(out)
    assert len(out["vel"]) == (2 if method == "pluto" else 3)
    if method == "pluto":
        assert "dx" in out
    assert set(dr.get_array(fields=[], **args)) == meta
    assert set(dr.get_array(fields=["B", "trc"], **args)) == meta


@pytest.mark.parametrize("method", ["athena", "yt", "pluto"])
def test_custom_fields_and_units(monkeypatch, method):
    """Derived callbacks load dependencies once without leaking them into output."""
    raw, data = fake_backend(monkeypatch, method)
    calls = []

    def base(get):
        calls.append("base")
        return get("rho") * 2

    fields = {"base": base, "first": lambda get: get("base") + 1,
              "second": lambda get: get("base") - 1}
    args = dict(fn="unused", N=0, dir_name="unused", dim=2, method=method)
    out = dr.get_array(fields=["first", "second"], field_fns=fields, **args)
    np.testing.assert_allclose(out["first"], raw["rho"] * 2 + 1)
    assert "rho" not in out and "base" not in out
    assert calls == ["base"]
    units = SimpleNamespace(KELVIN=10.0, mu=2.0)
    out = dr.get_array(fields=["T"], units=units, **args)
    np.testing.assert_allclose(out["T"], raw["press"] / raw["rho"] * 20)
    with pytest.raises(ValueError, match="cycle"):
        dr.get_array(fields=["loop"], field_fns={"loop": lambda get: get("loop")}, **args)
    with pytest.raises(ValueError, match="Unknown field"):
        dr.get_array(fields=["missing"], **args)


def test_reader_validation():
    """Bad backend arguments fail before importing optional backend packages."""
    for kwargs in ({"method": "bad"}, {"method": "athena"}, {"method": "yt"},
                   {"method": "pluto"},
                   {"method": "pluto", "N": 0, "dir_name": "unused", "dim": 4},
                   {"method": "pluto", "N": 0, "dir_name": "unused", "dim": 2.0}):
        with pytest.raises(ValueError):
            dr.get_array(**kwargs)


def test_legacy_wrappers(monkeypatch):
    """Existing calls retain metadata, user-variable and PLUTO unit conventions."""
    from own_package.athena import data_read as athena
    from own_package.pluto import data_read as pluto

    raw, data = fake_backend(monkeypatch, "athena")
    monkeypatch.setitem(sys.modules, "yt", None)
    monkeypatch.setitem(sys.modules, "own_package.pluto.pyPLUTO", None)
    assert set(athena.get_array_athena("unused", ["rho"])) == {"time", "rho"}
    out = athena.get_array_uservar_athena("unused")
    np.testing.assert_array_equal(out["user_out_var"], raw["user_out_var0"])
    out = dr.get_array(fn="unused", fields=["trc"], trc_flag=True)
    np.testing.assert_array_equal(out["trc"][0], raw["r0"])

    fake_backend(monkeypatch, "yt")
    assert set(athena.get_array_yt("unused", ["rho"])) == {"rho"}
    out = athena.get_array_uservar_yt("unused")
    np.testing.assert_array_equal(out["user_out_var"], raw["user_out_var"])

    fake_backend(monkeypatch, "pluto")
    out = pluto.get_array(0, "unused", ["temp", "coord", "B"], MHD_flag=True)
    assert set(out) == {"time", "nlast", "temp", "coord", "dx", "B"}
    ref = data["prs"] / data["rho"] * pluto.un.KELVIN * pluto.un.mu
    np.testing.assert_allclose(out["temp"], ref)
    pp = sys.modules["own_package.pluto.pyPLUTO"]

    def no_metadata(**kwargs):
        raise AssertionError("nlast_info should not run when disabled")

    monkeypatch.setattr(pp, "nlast_info", no_metadata)
    assert set(pluto.get_array(0, "unused", ["rho"], nlast_flag=False)) == {"time", "rho"}


def test_native_pluto_files(tmp_path):
    """Read a real tiny PLUTO grid and binary snapshot without mocking the backend."""
    (tmp_path / "grid.out").write_text(
        "# GEOMETRY: CARTESIAN\n2\n1 0 1\n2 1 2\n"
        "3\n1 0 1\n2 1 2\n3 2 3\n1\n1 0 1\n")
    (tmp_path / "dbl.out").write_text("0 1.5 0.1 1 single_file little rho prs vx1 vx2\n")
    rho = np.arange(1.0, 7.0).reshape(3, 2).T
    with (tmp_path / "data.0000.dbl").open("wb") as stream:
        for arr in (rho, rho * 2, rho * 3, rho * 4):
            arr.T.astype("<f8").tofile(stream)
    out = dr.get_array(N=0, dir_name=tmp_path, dim=2, method="pluto",
                       fields=["rho", "prs", "vel", "coord", "T"])
    np.testing.assert_array_equal(out["rho"], rho)
    np.testing.assert_array_equal(out["prs"], rho * 2)
    np.testing.assert_array_equal(out["vel"][1], rho * 4)
    np.testing.assert_allclose(out["T"], 2 * dr.un.KELVIN * dr.un.mu)
    assert out["time"] == 1.5 and out["nlast"] == 0
    assert [len(x) for x in out["coord"]] == [2, 3]


def test_native_athdf_file(tmp_path):
    """Read a one-block HDF5 snapshot through the actual bundled Athena reader."""
    h5py = pytest.importorskip("h5py")
    rho = np.arange(1.0, 25.0).reshape(4, 3, 2)
    path = tmp_path / "tiny.athdf"
    with h5py.File(path, "w") as stream:
        stream.attrs.update(MaxLevel=0, MeshBlockSize=[2, 3, 4], RootGridSize=[2, 3, 4],
                            NumMeshBlocks=1, Time=1.5, Coordinates=np.bytes_("cartesian"),
                            DatasetNames=np.array([b"prim"]), NumVariables=[2],
                            VariableNames=np.array([b"rho", b"press"]))
        stream["Levels"] = [0]
        stream["LogicalLocations"] = [[0, 0, 0]]
        for i, n in enumerate((2, 3, 4), 1):
            faces = np.linspace(0, 1, n + 1)
            stream.attrs[f"RootGridX{i}"] = [0, 1, 1]
            stream[f"x{i}f"] = faces[None, :]
            stream[f"x{i}v"] = ((faces[:-1] + faces[1:]) / 2)[None, :]
        stream["prim"] = np.stack((rho, rho * 2))[:, None, ...]
    out = dr.get_array(fn=path, fields=["rho", "T", "coord"])
    np.testing.assert_array_equal(out["rho"], rho)
    np.testing.assert_allclose(out["T"], 2 * dr.un.KELVIN * dr.un.mu)
    assert out["time"] == 1.5
    assert [len(x) for x in out["coord"]] == [2, 3, 4]
