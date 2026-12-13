"""Dictionary-driven versions of Hitesh's parameter-scan file generators."""

from pathlib import Path
import re


def write_template(params, template, output):
    """Fill !!NAME!! tags literally and create a new file; never execute its content."""
    values = dict(params)
    text = Path(template).read_text(encoding="utf-8")
    tags = re.compile(r"!!([A-Za-z_][A-Za-z0-9_]*)!!")
    names = set(tags.findall(text))
    missing = sorted(name for name in names if name not in values or values[name] is None)
    if missing:
        raise ValueError(f"Missing template values: {', '.join(missing)}")

    rendered = tags.sub(lambda match: str(values[match.group(1)]), text)
    if tags.search(rendered):
        raise ValueError("Replacement values contain unresolved !!NAME!! tags")

    output = Path(output)
    with output.open("x", encoding="utf-8") as stream:
        stream.write(rendered)
    return output


def jobscript_new(params, template, output):
    """Create a job script from resolved tag values, without compiling or submitting."""
    return write_template(params, template, output)


def input_new(params, template, output):
    """Create an Athena input; B_flag=False/0 zeroes the three magnetic tags."""
    values = dict(params)
    magnetic = values.pop("B_flag", True)
    if magnetic not in (False, True):
        raise ValueError("B_flag must be boolean or 0/1")
    if not magnetic:
        values.update(B_X=0.0, B_Y=0.0, B_Z=0.0)
    return write_template(values, template, output)
