# Worm2D package layout

The installable distribution contains the Python API, the `main_osc`
simulator, and four isolated legacy-model executables retained for regression
and reproducibility tests.

## Source layout

- `src/worm2d/`: public Python package.
- `native/simulator/`: only the simulator and evolution classes required by
  the `main_osc` model families (W2DCE, W2DCESR, W2DSR, W2D18, W2D21, W2DCO
  and the W2Dosc variants).
- `native/`: shared body, nervous-system, muscle, search, and utility classes.
- `native/neuromlLocal/`: C++ bridge classes required by `main_osc`.
- `legacy/example/`: original example model and its own `main` executable.
- `legacy/rs18/`: 2018 model and its own `main` executable.
- `legacy/co/`: chemotaxis/orientation model and its own `main` executable.
- `legacy/net21/`: 2021 network model and its own `main` executable.
- `src/worm2d/neuroml/`: optional Python NeuroML integration (`worm2d.neuroml`).
- `src/worm2d/notebooks/`: example notebooks, shipped with the package.
- `src/worm2d/models/`: bundled model input files.
- `tests/`: OMV regression tests (`.omt`/`.mep`) and the scripts they run.
- `test_files/`: pytest unit tests for the Python package (not in the sdist).
- `test_all.sh`: the selected `main_osc` and legacy regression suite.

The source distribution includes only the selected OMV tests, these four
legacy model families, and their input fixtures. Other model families,
generated results, papers, notebooks outside `src/worm2d/notebooks/`, and
historical experiment directories are not packaged. `sdist.include` in
`pyproject.toml` is an explicit allowlist, so new files must be added there.

All Python code is in the `worm2d` package; there are no root-level Python
modules. Import from `worm2d` (for example `worm2d.runner`, which replaces the
old `run_main.py`).

## Building

Install from the source tree (`pip` builds the C++ through scikit-build-core
and CMake):

```bash
pip install .[all]        # add -v to see the CMake and compiler output
```

Build the native executables directly:

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --target main_osc legacy_example_main legacy_rs18_main \
    legacy_co_main legacy_net21_main
```

`make -C Worm2D main_osc` is a source-tree shortcut that runs the same CMake
build and copies `main_osc` into `Worm2D/`.

Build an installable wheel:

```bash
python -m pip install build
python -m build
```

Run the unit tests against the installed package with `python -m pytest test_files`
(`./test_all.sh` also runs them, including in quick `-q` mode).

Test the resulting wheel from a clean virtual environment and from a working
directory outside this repository. This verifies that imports and executable
discovery do not depend on the source checkout.

## History and recovery

Migration commits use `git mv`, so history for moved files is available with
`git log --follow <path>`. The `test_apdp10` branch remains at the pre-migration
commit and can be checked out to recover the former layout.
