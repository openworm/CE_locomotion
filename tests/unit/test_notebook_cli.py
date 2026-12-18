import json
import sys
from importlib.resources import files

import pytest

from worm2d import cli, workspace
from worm2d.helper_funcs import (
    get_worm_json,
    set_cell_parameter,
    validate_w2dsr_json_file,
)


@pytest.mark.parametrize(
    ("flags", "filename", "model_name"),
    [
        ([], "Worm2D_User_Workspace.ipynb", "w2d18"),
        (["--hello-world"], "Worm2D_Hello_World.ipynb", "w2d18"),
        (["--w2d18-swing"], "Worm2D_Hello_World_Swing.ipynb", "w2d18_2"),
        (["--w2d18-network"], "Worm2D_Hello_World_W2D18_Network.ipynb", "w2d18_2"),
        (["--w2d21"], "Worm2D_Hello_World_W2D21.ipynb", "w2d21"),
    ],
)
def test_notebook_command_exports_clean_starter(
    tmp_path, monkeypatch, flags, filename, model_name
):
    workspace = tmp_path / "workspace"
    monkeypatch.setattr(sys, "argv", ["worm2d", "notebook", *flags, str(workspace)])
    cli.main()

    notebook = json.loads((workspace / filename).read_text())
    assert notebook["nbformat"] == 4
    for cell in notebook["cells"]:
        if cell["cell_type"] == "code":
            assert cell["outputs"] == []
            assert cell["execution_count"] is None
            compile("".join(cell["source"]), cell["id"], "exec")
    model = workspace / "example_model" / "worm_data_worm.json"
    bundled = files("worm2d").joinpath("models", model_name)
    assert model.read_bytes() == bundled.joinpath(model.name).read_bytes()
    validate_w2dsr_json_file(model)
    fitness = model.with_name("fitness.dat")
    if "--w2d18-swing" in flags:
        assert fitness.read_bytes() == bundled.joinpath(fitness.name).read_bytes()
    else:
        assert not fitness.exists()
    assert not model.with_name("search.cpt").exists()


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


def test_workspace_stages_edits_without_changing_resume_input(tmp_path, monkeypatch):
    cli._copy_notebook([str(tmp_path)])
    output, baseline, _ = workspace.prepare_workspace(
        model_name="W2DSR",
        input_directory=tmp_path / "example_model",
        output_directory=tmp_path / "output",
        input_json_filename="worm_data_worm.json",
    )
    original = (baseline / "worm_data_worm.json").read_bytes()
    model = workspace.load_edit_model("W2DSR", baseline)
    edited = set_cell_parameter(model, "RMDD_0", "bias", -3.25)
    calls = []
    monkeypatch.setattr(workspace, "run", lambda **kwargs: calls.append(kwargs))

    initial = workspace.run_model(output, "W2DSR", model, run_name="initial")
    (initial / "search.cpt").touch()
    previous = (initial / "worm_data_worm.json").read_bytes()
    workspace.run_model(
        output, "W2DSR", edited, run_name="initial", continue_run=True, doEvol=True
    )
    assert calls[-1]["doCPT"] and calls[-1]["contEvol"]
    assert (initial / "worm_data_worm.json").read_bytes() == previous

    branch = workspace.run_model(
        output, "W2DSR", edited, run_name="branch", simduration=5
    )
    assert not calls[-1]["doCPT"]
    assert calls[-1]["simduration"] == 5
    assert get_worm_json(branch) == edited
    assert (baseline / "worm_data_worm.json").read_bytes() == original


def test_workspace_plots_fitness_without_parameter_history(tmp_path, monkeypatch):
    (tmp_path / "fitness.dat").write_text("10 0.8 0.4 0.1\n11 0.9 0.5 0.1\n")
    shown = []
    monkeypatch.setattr(workspace, "show_saved_figure", shown.append)

    workspace.plot_evolution_history(tmp_path, generation_range=(10, 11))

    assert shown == [tmp_path / "EvoHist_fitness.png"]
    assert shown[0].stat().st_size > 0
