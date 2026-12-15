import json
import sys

import pytest

from worm2d import cli
from worm2d.helper_funcs import validate_w2dsr_json_file


def test_notebook_command_exports_clean_starter(tmp_path, monkeypatch):
    workspace = tmp_path / "workspace"
    monkeypatch.setattr(sys, "argv", ["worm2d", "notebook", str(workspace)])
    cli.main()

    notebook = json.loads((workspace / "Worm2D_User_Workspace.ipynb").read_text())
    assert notebook["nbformat"] == 4
    for cell in notebook["cells"]:
        if cell["cell_type"] == "code":
            assert cell["outputs"] == []
            assert cell["execution_count"] is None
            compile("".join(cell["source"]), cell["id"], "exec")
    validate_w2dsr_json_file(workspace / "example_model" / "worm_data_worm.json")


@pytest.mark.parametrize(
    "existing", ["Worm2D_User_Workspace.ipynb", "example_model/worm_data_worm.json"]
)
def test_notebook_command_refuses_existing_files(tmp_path, monkeypatch, existing):
    monkeypatch.chdir(tmp_path)
    destination = tmp_path / existing
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text("keep my edits")
    monkeypatch.setattr(sys, "argv", ["worm2d", "notebook"])

    with pytest.raises(SystemExit, match="2"):
        cli.main()

    assert destination.read_text() == "keep my edits"
    assert [path for path in tmp_path.rglob("*") if path.is_file()] == [destination]
