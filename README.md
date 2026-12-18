# Worm2D

Worm2D constructs and optimizes configurable neuromechanical models of
_C. elegans_ locomotion. The installable package contains the Python API,
configuration and plotting helpers, and the JSON-configurable `main_osc` C++
simulator. The legacy `main` executable is not part of the package.

## Installation

Worm2D requires a C++ compiler, CMake, Python development headers, and the
`nlohmann-json` headers. From a source checkout, install it with:

```bash
python -m pip install .
```

For editable Python development:

```bash
python -m pip install --editable .
```

## Jupyter Workspace

Install the notebook dependencies and copy the workspace into a directory
where you want to keep your experiments:

```bash
python -m pip install 'worm2d[notebooks]'
worm2d notebook my-workspace
cd my-workspace
jupyter notebook Worm2D_User_Workspace.ipynb
```

Omit `my-workspace` to copy the notebook and example model into the current
directory. The command does not overwrite either file. From a source checkout,
use `python -m pip install '.[notebooks]'` instead.

Run sections 1–4 for a short simulation with the bundled W2D18 example. In
section 2, change `input_directory` to use your own W2DSR configuration. The
notebook preserves a baseline copy and writes edits and results to named run
folders. It does not require the LLM factory. Install `worm2d[neuroml]` in the
same environment to use the optional NeuroML cell.

For a single simulation with no model editing, export the Hello World notebook:

```bash
worm2d notebook --hello-world my-hello-world
cd my-hello-world
jupyter notebook Worm2D_Hello_World.ipynb
```

Run the first code cell to simulate the bundled W2D18 configuration, then
the second to display its ExampleActivity figure. Both export
commands use the same packaged starter model in `src/worm2d/models/w2d18/`
and copy it into `example_model/` alongside the notebook.

For a worked optimization example, run `worm2d notebook --w2d18-swing
my-w2d18-swing` and open `Worm2D_Hello_World_Swing.ipynb` in that directory.
It simulates the bundled `w2d18_2` model, shows the head circuit, adds a salt
sensor using the Python helpers, and runs a 30-generation EvoCO2 optimization
followed by an 800-second simulation. No LLM or recipe is needed.

For a three-stage network editing example, run
`worm2d notebook --w2d18-network my-w2d18-network` and open
`Worm2D_Hello_World_W2D18_Network.ipynb`. It compares the bundled W2D18 model
before and after two sets of edits using 30-second simulations, activity
traces, and circuit diagrams centered on DB_0.

For the W2D21 example, run `worm2d notebook --w2d21 my-w2d21` and open
`Worm2D_Hello_World_W2D21.ipynb` in that directory. It runs the baseline model,
recreates the AS_1 electrical and muscle-to-body edits, and runs a 20-generation
Evo21 optimization. It includes a sweep of the shared AS-cell bias.

## Python API

```python
from worm2d import run

run(
    modelName="W2DSR",
    inputFolderName="input_model",
    outputFolderName="output_model",
    overwrite=True,
)
```

The installed package locates its bundled `main_osc` executable automatically.
The `modelFolder` argument remains available as an explicit development
override. In a source checkout, existing root-level imports such as
`from run_main import run` remain supported by compatibility modules.

See `PACKAGING.md` for the source layout, native build commands, testing, and
migration notes.
