import subprocess

import pytest

from own_package.athena.run_files import input_new, jobscript_new


def test_job_template(tmp_path):
    """Generate an inert, shell-valid job file with the original tag names."""
    template = tmp_path / "job_template.sh"
    output = tmp_path / "job.sh"
    marker = tmp_path / "must_not_exist"
    template.write_text(
        "#!/bin/bash\n#SBATCH -J !!JOB_NAME!!\n#SBATCH -p !!QUEUE!!\n"
        "#SBATCH --nodes=!!NODES!!\n#SBATCH --ntasks-per-node=!!NTASKS_PER_NODE!!\n"
        "#SBATCH --time=!!TIME_LIMIT!!\ncd '!!WORK_DIR!!'\n"
        "echo ${SLURM_JOB_ID} !!INPUT_FILE!! !!TIME_LIMIT_RST!!\n"
        f"touch '{marker}'\n")
    values = {"JOB_NAME": "demo", "QUEUE": "test", "NODES": 2, "NTASKS_PER_NODE": 8,
              "TIME_LIMIT": "01:00:00", "TIME_LIMIT_RST": "00:55:00",
              "WORK_DIR": "/example/run dir", "INPUT_FILE": "athinput.turb"}
    result = jobscript_new(values, template, output)
    assert result == output and not marker.exists()
    assert "${SLURM_JOB_ID}" in output.read_text()
    assert "!!" not in output.read_text()
    assert "#SBATCH --nodes=2" in output.read_text()
    subprocess.run(["bash", "-n", str(output)], check=True, capture_output=True)


def test_input_magnetic_flag(tmp_path):
    """Resolved values substitute literally and disabled magnetic fields become zero."""
    template = tmp_path / "athinput_template.turb"
    template.write_text("<mesh>\nnx1 = !!NX1!!\nx1min = !!X1MIN!!\n"
                        "<problem>\nB1 = !!B_X!!\nB2 = !!B_Y!!\nB3 = !!B_Z!!\n")
    values = {"NX1": 64, "X1MIN": -0.5, "B_flag": 0, "B_X": 7, "B_Y": 8, "B_Z": 9}
    output = tmp_path / "athinput.hydro"
    input_new(values, template, output)
    assert output.read_text() == "<mesh>\nnx1 = 64\nx1min = -0.5\n<problem>\nB1 = 0.0\nB2 = 0.0\nB3 = 0.0\n"
    assert values["B_X"] == 7 and values["B_flag"] == 0
    values["B_flag"] = True
    input_new(values, template, tmp_path / "athinput.mhd")
    assert "B3 = 9" in (tmp_path / "athinput.mhd").read_text()


def test_template_failures_preserve_files(tmp_path):
    """Missing/unresolved tags fail before writing; existing results are not clobbered."""
    template = tmp_path / "template"
    template.write_text("name=!!NAME!!\n")
    output = tmp_path / "result"
    for values in ({}, {"NAME": None}, {"NAME": "!!OTHER!!"}):
        with pytest.raises(ValueError):
            jobscript_new(values, template, output)
        assert not output.exists()
    output.write_text("keep me")
    with pytest.raises(FileExistsError):
        jobscript_new({"NAME": "new"}, template, output)
    assert output.read_text() == "keep me"
