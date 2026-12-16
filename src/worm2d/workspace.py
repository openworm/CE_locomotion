"""Notebook workflow helpers for the packaged Worm2D workspace."""

import json
import subprocess
import sys
from copy import deepcopy
from importlib.util import find_spec
from pathlib import Path
from shutil import copyfile, which
from tempfile import TemporaryDirectory

import matplotlib.pyplot as plt

from . import helper_funcs as hf, load_data
from .runner import run


CODED_MODELS = {
    "W2D18": ("Evo18", "exampleRunRS18W2D"),
    "W2D21": ("Evo21", "exampleRun21W2D"),
    "W2DCE": ("EvoCE", "exampleRunW2DCE"),
}


def _workspace_subfolder(parent, name):
    if not name or name in {".", ".."} or Path(name).name != name:
        raise ValueError("Enter a single folder name, not a path.")
    folder = parent / name
    if folder.is_symlink():
        raise ValueError(f"Choose a folder that is not a symbolic link: {folder}")
    return folder


def show_saved_figure(path):
    from IPython.display import Image, display

    display(Image(filename=str(path)))


def show_figure(figure):
    from IPython.display import display

    plt.close(figure)
    display(figure)


def show_wconviewer_video(
    wcon_file, *, start_time=None, end_time=None, zoom_to_worm=False, show_head=True
):
    """Render a WCON recording inline using the optional OpenWorm WCONViewer."""
    from IPython.display import Video, display

    wcon_file = Path(wcon_file)
    if not wcon_file.is_file():
        raise FileNotFoundError(f"No WCON recording at {wcon_file}")
    if find_spec("wconviewer") is None:
        raise ModuleNotFoundError(
            "Install WCONViewer in this kernel: %pip install WCONViewer"
        )
    if which("ffmpeg") is None:
        raise RuntimeError("WCONViewer needs ffmpeg on PATH to render an inline video.")

    with TemporaryDirectory(prefix="worm2d-wconviewer-") as folder:
        recording = Path(folder) / "motion.wcon"
        copyfile(wcon_file, recording)
        command = [sys.executable, "-m", "wconviewer", str(recording), "-nogui"]
        if zoom_to_worm:
            command.append("--zoom_to_worm")
        if show_head:
            command.append("--show_head")
        for flag, value in (("--start_time", start_time), ("--end_time", end_time)):
            if value is not None:
                command.extend((flag, str(value)))
        result = subprocess.run(command, capture_output=True, text=True)
        video = recording.with_suffix(".mp4")
        if result.returncode != 0 or not video.is_file():
            details = result.stderr.strip() or result.stdout.strip()
            raise RuntimeError(f"WCONViewer did not produce an MP4. {details}".strip())
        display(Video(filename=str(video), embed=True))


def show_wconviewer_interactive(
    wcon_file,
    *,
    start_time=None,
    end_time=None,
    zoom_to_worm=False,
    show_head=True,
    start_play=False,
):
    """Display WCONViewer's live controls using Jupyter's widget backend."""
    from IPython import get_ipython
    from IPython.display import display

    wcon_file = Path(wcon_file)
    if not wcon_file.is_file():
        raise FileNotFoundError(f"No WCON recording at {wcon_file}")
    if find_spec("wconviewer") is None or find_spec("ipympl") is None:
        raise ModuleNotFoundError(
            "Install the viewer and widget backend in this kernel: "
            "%pip install WCONViewer ipympl"
        )
    shell = get_ipython()
    if shell is None or getattr(shell, "kernel", None) is None:
        raise RuntimeError("The interactive WCON viewer requires a Jupyter kernel.")
    shell.run_line_magic("matplotlib", "widget")

    from wconviewer.Player import Player
    from wconviewer.WormView import WormView

    with plt.ioff():
        view = WormView(show_head=show_head, zoom_to_worm=zoom_to_worm)
        figure, _ = view.get_plot(
            str(wcon_file), start_time=start_time, end_time=end_time
        )
        player = Player(
            figure,
            view.update,
            maxi=len(view.wcon.times) - 1,
            times=list(view.wcon.times),
            t_units=view.wcon.t_units_used,
            grid_state=view.show_grid,
            zoom_state=view.zoom_to_worm,
            head_trace_state=view.show_head_trace,
            mean_trace_state=view.show_mean_trace,
            on_toggle_grid=view.set_show_grid,
            on_toggle_zoom=view.set_zoom_to_worm,
            on_toggle_head_trace=view.set_show_head_trace,
            on_toggle_mean_trace=view.set_show_mean_trace,
            start_play=start_play,
        )
        view.update(0)
    display(figure.canvas)
    return player


def prepare_workspace(
    *, model_name, input_directory, output_directory, input_json_filename
):
    if model_name != "W2DSR" and model_name not in CODED_MODELS:
        raise ValueError("Choose W2DSR, W2D18, W2D21, or W2DCE.")
    output_dir = Path(output_directory).expanduser().resolve()
    figure_dir = _workspace_subfolder(output_dir, "figures")
    model_dir = _workspace_subfolder(output_dir, "model")
    if model_name == "W2DSR":
        baseline = model_dir / "worm_data_worm.json"
        if baseline.is_symlink():
            raise ValueError(f"The baseline must not be a symbolic link: {baseline}")
        if baseline.is_file():
            print(f"Using existing baseline: {baseline}")
        else:
            if input_directory is None:
                raise ValueError("Set input_directory to initialize this workspace.")
            input_dir = Path(input_directory).expanduser().resolve()
            source = (input_dir / input_json_filename).resolve()
            if not source.is_relative_to(input_dir):
                raise ValueError("The input JSON must be inside input_directory.")
            if output_dir.is_relative_to(input_dir) or input_dir.is_relative_to(
                output_dir
            ):
                raise ValueError(
                    "Choose a separate output directory, outside the input directory."
                )
            source_bytes = source.read_bytes()
            json.loads(source_bytes)
            model_dir.mkdir(parents=True, exist_ok=True)
            with baseline.open("xb") as dest:
                dest.write(source_bytes)
            print(f"Copied {source} to baseline: {baseline}")
    else:
        print(f"Using the coded {model_name} model; no input directory needed.")
    figure_dir.mkdir(parents=True, exist_ok=True)
    print(f"Workspace: {output_dir}")
    return output_dir, model_dir, figure_dir


def load_edit_model(model_name, model_dir, base_model_directory=None):
    if model_name != "W2DSR":
        return None
    edit_base_dir = (
        model_dir
        if base_model_directory is None
        else Path(base_model_directory).expanduser().resolve()
    )
    model_data = hf.get_worm_json(edit_base_dir)
    print(f"Editing a copy of the configuration in: {edit_base_dir}")
    return model_data


def validate_edits(model_name, model_data):
    if model_name == "W2DSR":
        hf.validate_w2dsr_json(model_data, source_name="workspace model")
        print("Validated the edited configuration. No file was written.")


def run_model(
    output_dir,
    model_name,
    model_data,
    *,
    run_name,
    continue_run=False,
    genotype_file=None,
    doEvol=False,
    evo_type=None,
    **run_options,
):
    if run_name in {"model", "figures", "sweeps"}:
        raise ValueError("Choose a run name other than model, figures, or sweeps.")
    run_dir = _workspace_subfolder(output_dir, run_name)
    if continue_run and not run_dir.is_dir():
        raise FileNotFoundError(f"No existing run in {run_dir}")
    if not continue_run and run_dir.exists():
        raise FileExistsError(f"{run_dir} already exists. Choose a new run_name.")

    resume_checkpoint = continue_run and doEvol
    if resume_checkpoint and not (run_dir / "search.cpt").is_file():
        raise FileNotFoundError(f"No search.cpt in {run_dir}")

    input_staged = False
    if model_name == "W2DSR":
        if resume_checkpoint:
            hf.validate_w2dsr_json(hf.get_worm_json(run_dir), source_name=str(run_dir))
        else:
            hf.validate_w2dsr_json(model_data, source_name="edited configuration")
            if (run_dir / "worm_data_worm.json").is_symlink():
                raise ValueError(
                    f"Refusing to overwrite a configuration symlink in {run_dir}"
                )
            run_dir.mkdir(parents=True, exist_ok=continue_run)
            hf.write_worm_json(run_dir, deepcopy(model_data))
            input_staged = True
    else:
        default_evo_type, example_folder = CODED_MODELS[model_name]
        if doEvol and evo_type is None and not continue_run:
            evo_type = default_evo_type
        if not doEvol:
            if continue_run:
                if not (run_dir / "best.gen.dat").is_file():
                    raise FileNotFoundError(f"No best.gen.dat in {run_dir}")
            else:
                if genotype_file is None:
                    cwd = Path.cwd()
                    candidates = (
                        parent / example_folder / "best.gen.dat"
                        for parent in (cwd, *cwd.parents)
                    )
                    genotype = next(
                        (candidate for candidate in candidates if candidate.is_file()),
                        None,
                    )
                else:
                    genotype = Path(genotype_file).expanduser().resolve()
                if genotype is None or not genotype.is_file():
                    raise FileNotFoundError(
                        f"Set genotype_file to a {model_name} best.gen.dat, or set doEvol=True "
                        "to generate a genotype by optimization."
                    )
                run_dir.mkdir(parents=True, exist_ok=False)
                copyfile(genotype, run_dir / "best.gen.dat")
                input_staged = True
                print(f"Using genotype: {genotype}")

    run(
        modelName=model_name,
        inputFolderName=None,
        outputFolderName=str(run_dir),
        overwrite=continue_run or input_staged,
        doRun=True,
        doNML=False,
        doPlotEvol=False,
        doCPT=resume_checkpoint,
        contEvol=resume_checkpoint,
        doEvol=doEvol,
        **({"evo_type": evo_type} if evo_type is not None else {}),
        **{key: value for key, value in run_options.items() if value is not None},
    )
    print(f"Run output: {run_dir}")
    return run_dir


def select_results(
    output_dir,
    model_name,
    model_data,
    *,
    results_directory=None,
    analysis_run_name,
    inspect_run_model=True,
):
    results_dir = (
        _workspace_subfolder(output_dir, analysis_run_name)
        if results_directory is None
        else Path(results_directory).expanduser().resolve()
    )
    if model_name != "W2DSR" or inspect_run_model:
        inspection_model = hf.get_worm_json(results_dir)
        inspection_source = str(results_dir)
    else:
        if model_data is None:
            raise ValueError("Run the edit cell or set inspect_run_model=True.")
        inspection_model = model_data
        inspection_source = "edited configuration in memory"
    print(f"Config views: {inspection_source}")
    print(f"Results plots: {results_dir}")
    return results_dir, inspection_model, inspection_source


def connection_cells(model, cell_names=None):
    if cell_names is None:
        return list(model["nervous_system"]["cells"])[:1]
    return cell_names


def show_evotag(inspection_model, figure_dir, *, evotag_name=None):
    if evotag_name is None:
        print(
            "Available evotags:",
            ", ".join(inspection_model.get("evolvable_ranges", {})) or "none",
        )
    else:
        tagged = hf.find_evotag_objects(inspection_model, evotag_name)
        if tagged:
            show_figure(
                load_data.plot_json_table(
                    json_data=tagged,
                    output_folder=str(figure_dir),
                    filename="evotag.png",
                    max_lines=None,
                    hide_messages=True,
                )
            )
        else:
            print(f"No parameters use {evotag_name!r}.")


def plot_evolution_history(results_dir, *, evo_av_len=10, generation_range=None):
    if not (results_dir / "genhistory.dat").is_file():
        fitness_path = results_dir / "fitness.dat"
        if not fitness_path.is_file():
            print(f"No evolution history found in {results_dir}.")
            return
        figure_path = results_dir / "EvoHist_fitness.png"
        with plt.ioff():
            load_data.plot_evohist_fitness(
                load_data.getAvData(str(fitness_path)),
                figure_path,
                generation_range=generation_range,
            )
        show_saved_figure(figure_path)
        return

    with plt.ioff():
        previous_figures = set(plt.get_fignums())
        try:
            load_data.plot_evohist(
                str(results_dir),
                evo_av_len=evo_av_len,
                generation_range=generation_range,
            )
            load_data.plot_evolution_averages(str(results_dir))
        finally:
            for number in set(plt.get_fignums()) - previous_figures:
                plt.close(number)
    for filename in (
        "EvoHist.png",
        "EvoHist_fitness.png",
        "Evolution_averages_2.png",
        "Evolution_averages_best.png",
    ):
        if (results_dir / filename).is_file():
            show_saved_figure(results_dir / filename)


def run_neuroml(
    output_dir,
    inspection_model,
    inspection_source,
    *,
    nml_run_name,
    nml_include_muscles,
    nml_muscle_step,
    nml_simduration,
    nml_simtransient,
):
    from worm2d.neuroml.regenerate import run as regenerate_run

    nml_dir = _workspace_subfolder(output_dir, nml_run_name)
    hf.validate_w2dsr_json(inspection_model, source_name=inspection_source)
    nml_dir.mkdir(parents=True, exist_ok=False)
    hf.write_worm_json(str(nml_dir), deepcopy(inspection_model))
    regenerate_run(
        folder=str(nml_dir), output_folder=str(nml_dir), doMuscles=nml_include_muscles
    )
    run(
        modelName="W2DSR",
        inputFolderName=str(nml_dir),
        outputFolderName=str(nml_dir),
        overwrite=True,
        doRun=True,
        doTestRun=True,
        doPlotEvol=False,
        doEvol=False,
        doCPT=False,
        contEvol=False,
        doNML=True,
        doMuscSim=nml_include_muscles,
        nml_muscle_step=nml_muscle_step,
        simduration=nml_simduration,
        simtransient=nml_simtransient,
        random_initial_state=False,
    )
    results_dir = nml_dir
    print(f"NeuroML results: {results_dir}")
    return results_dir


def run_sweep(
    output_dir,
    inspection_model,
    *,
    sweep_name,
    sweep_mode,
    json_paths,
    evotags,
    sweep_values,
    sweep_simduration,
    sweep_simtransient,
    sweep_seed,
):
    if sweep_mode not in {"path", "evotag"}:
        raise ValueError("sweep_mode must be 'path' or 'evotag'.")
    targets, setter = (
        (json_paths, hf.set_json_value)
        if sweep_mode == "path"
        else (evotags, hf.set_evotag_value)
    )
    if (
        not targets
        or not sweep_values
        or any(len(values) != len(targets) for values in sweep_values)
    ):
        raise ValueError(
            "Supply a nonempty tuple of values per condition, one value per target."
        )

    sweep_root = _workspace_subfolder(
        _workspace_subfolder(output_dir, "sweeps"), sweep_name
    )
    conditions = []
    for index, values in enumerate(sweep_values, start=1):
        config = deepcopy(inspection_model)
        for target, value in zip(targets, values):
            config = setter(config, target, value)
        folder = sweep_root / f"condition_{index:03d}"
        hf.validate_w2dsr_json(config, source_name=str(folder))
        conditions.append((folder, config))

    sweep_root.mkdir(parents=True, exist_ok=False)
    for folder, config in conditions:
        print(f"Running {folder.name}")
        hf.write_worm_json(str(folder), config)
        run(
            modelName="W2DSR",
            inputFolderName=None,
            outputFolderName=str(folder),
            overwrite=True,
            doRun=True,
            doTestRun=True,
            doPlotEvol=False,
            doNML=False,
            doEvol=False,
            doCPT=False,
            contEvol=False,
            simduration=sweep_simduration,
            simtransient=sweep_simtransient,
            RandSeed=sweep_seed,
            random_initial_state=False,
        )
    summary = dict(
        mode=sweep_mode,
        targets=targets,
        values=sweep_values,
        subfolders=[folder.name for folder, _ in conditions],
    )
    (sweep_root / "conditions.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )
    print(f"Sweep output: {sweep_root}")
    return sweep_root


def plot_sweep(
    output_dir,
    *,
    plot_sweep_name,
    sweep_x_values,
    sweep_x_label,
    properties,
    panel_columns,
    label_scale,
):
    sweep_root = _workspace_subfolder(
        _workspace_subfolder(output_dir, "sweeps"), plot_sweep_name
    )
    summary = json.loads((sweep_root / "conditions.json").read_text(encoding="utf-8"))
    conditions = summary["values"]
    labels = [", ".join(map(str, values)) for values in conditions]
    single_numeric_target = len(summary["targets"]) == 1 and all(
        isinstance(values[0], (float, int)) for values in conditions
    )
    if sweep_x_values is None:
        sweep_x_values = (
            [values[0] for values in conditions]
            if single_numeric_target
            else list(range(1, len(conditions) + 1))
        )
    if sweep_x_label is None:
        target = summary["targets"][0]
        sweep_x_label = (
            (" / ".join(map(str, target)) if isinstance(target, list) else target)
            if single_numeric_target
            else "Condition"
        )

    with plt.ioff():
        previous_figures = set(plt.get_fignums())
        try:
            load_data.plot_motion_all(
                str(sweep_root),
                subfolders=summary["subfolders"],
                legend_names=labels,
                label_scale=label_scale,
                show_legend=True,
            )
            trajectory_figure, trajectory_results = (
                load_data.plot_trajectory_properties(
                    str(sweep_root),
                    subfolders=summary["subfolders"],
                    x_values=sweep_x_values,
                    x_label=sweep_x_label,
                    properties=properties,
                    panel_columns=panel_columns,
                    label_scale=label_scale,
                )
            )
        finally:
            for number in set(plt.get_fignums()) - previous_figures:
                plt.close(number)
    for filename in ("motion_all.png", "motion_all_mean.png"):
        show_saved_figure(sweep_root / filename)
    show_figure(trajectory_figure)
    return trajectory_results
