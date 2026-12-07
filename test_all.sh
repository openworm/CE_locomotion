#!/bin/bash
set -euox pipefail

quick_test=0
if [[ $# -eq 1 && $1 == "-q" ]]; then
    quick_test=1
fi

omv_args=()
if [[ ${OSTYPE:-} == darwin* ]]; then
    omv_args+=(--exit-zero)
fi

# Build the JSON-configurable simulator and the four isolated legacy models.
make -C Worm2D clean
make -C Worm2D -j4 main_osc
make -C legacy/example clean
make -C legacy/example -j4 main
make -C legacy/rs18 clean
make -C legacy/rs18 -j4 main
make -C legacy/co clean
make -C legacy/co -j4 main
make -C legacy/net21 clean
make -C legacy/net21 -j4 main

ruff format \
    src/worm2d \
    run_main.py helper_funcs.py load_data.py W2Djson_utils.py F2_fig_behavior.py \
    run*.py test*.py \
    tests/test*.py
ruff check \
    src/worm2d \
    run_main.py helper_funcs.py load_data.py W2Djson_utils.py F2_fig_behavior.py \
    run*.py test*.py \
    tests/test*.py

if [[ $quick_test -eq 1 ]]; then
    exit 0
fi

rm -rf \
    testruns/W2D18 testruns/W2D18gen testruns/W2DSR18 \
    testruns/W2DSR18E testruns/W2D18genE testruns/W2DSR18srm \
    testruns/izq_sim_W2D21 testruns/W2D21 testruns/W2D21E \
    testruns/W2DSRE21 testruns/W2DSR21 testruns/W2DCE \
    testruns/W2DCEs testruns/W2DSR testruns/W2DSRE \
    testruns/W2DCEE testruns/W2DCEFR testruns/W2DCEFRv2 \
    testruns/W2DSRFR testruns/W2DCEanm testruns/W2DCEanm2 \
    testruns/COW2DSR2/run testruns/W2D18L/run \
    testruns/W2DSRFRswitch testruns/osc_sim testruns/osc_sim_21 \
    testruns/osc_sim_21all testruns/W2DCO testruns/W2DCEa \
    testruns/example testruns/2018 testruns/CO testruns/2021

cd tests

# Isolated legacy-model regressions.
#omv test -V .test.example.omt
#omv test -V .test.2018.omt "${omv_args[@]}"
omv test -V .test.CO.omt 
#omv test -V .test.2021.omt 

# CE-derived models.
#omv test -V .test.W2DCE.omt 
#omv test -V .test.W2DCEs.omt 
#omv test -V .test.W2DSR.omt 
#omv test -V .test.W2DSRE.omt 
#omv test -V .test.W2DCEE.omt 
#omv test -V .test.W2DCEFR.omt "${omv_args[@]}"
#omv test -V .test.W2DCEFRv2.omt "${omv_args[@]}"
#omv test -V .test.W2DSRFR.omt "${omv_args[@]}"
#omv test -V .test.W2DCEanm.omt 
#omv test -V .test.W2DCEanm2.omt
#omv test -V .test.W2DCEa.omt 
#omv test -V .test.W2DSRFRswitch.omt "${omv_args[@]}"

# 2018-derived models.
#omv test -V .test.W2D18.omt "${omv_args[@]}"
#omv test -V .test.W2D18gen.omt "${omv_args[@]}"
#omv test -V .test.W2DSR18.omt "${omv_args[@]}"
#omv test -V .test.W2DSR18E.omt "${omv_args[@]}"
#omv test -V .test.W2D18genE.omt "${omv_args[@]}"
#omv test -V .test.W2DSR18srm.omt "${omv_args[@]}"

# 2021-derived models. The first test creates the shared source model.
#omv test -V .test.izq_sim_W2D21.omt
#omv test -V .test.W2D21.omt 
#omv test -V .test.W2D21E.omt
#omv test -V .test.W2DSRE21.omt 
#omv test -V .test.W2DSR21.omt 

# Additional model and oscillator regressions.
#omv test -V .test.COW2DSR2.omt 
#omv test -V .test.W2D18L.omt 
#omv test -V .test.osc_sim.omt "${omv_args[@]}"
#omv test -V .test.osc_sim_21.omt 
#omv test -V .test.osc_sim_21all.omt
#omv test -V .test.W2DCO.omt
