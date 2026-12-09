from worm2d.runner import run
from worm2d.neuroml.regenerate import run as regenerate_run

import worm2d.helper_funcs as hf

doOrig = True
doNML = False
doMuscles = False

# indir = 'COW2DSRE_test_3'
indir = "run"
# indir = 'COW2DSRE_test'
outdir = "run"
pfolder = "../testruns/W2DSRFRswitch"
# pfolder = 'notebooks'

inputFolderName = "../testruns/W2DCEFR/run"
outputFolderName = pfolder + "/" + outdir

doInputFolder = True
renewJson = True

args = dict(
    simduration=20,
    simtransient=10,
    duration=10,
    transient=10,
    maxGens=15,
    popSize=10,
    RandSeed=987,
    modelName="W2DSR",
    modelFolder="Worm2D",
    outputFolderName=outputFolderName,
    doEvol=True,
    overwrite=True,
    checkPointInterval=5,
    reRand=True,
    doPlotEvol=True,
    doNML=False,
    doCPT=True,
    evo_type="EvoCE",
    doReverse=2,
    SRType="None",
    ABLevel=3,
    doForwardFirst=False,
    # SRType="SR_TRANS_CONTRACT",
    # SRType = "SR_TRANS_STRETCH",
    # SRType = "SR_TRANS_ABS",
    # SRType = "SR_TRANS_NEG"
    randInitState=True,
    # MutVar = 0.5
    doOrigMuscInput=False,
    doOrigSRInput=False,
    doLegacy=False,
    SRZeroGainsType=1,
    # doLegacy = True
    debug=True,
    doTestRun=True,
)

if doInputFolder is True:
    args["inputFolderName"] = inputFolderName
    hf.delete_directory(outputFolderName)

    if renewJson is True:
        json_data = hf.get_worm_json(inputFolderName)
        json_data = hf.set_input_switcher_schedule(
            json_data,
            time_periods=[20, 10],
            input_indices=[1, 0],
            time_offset=0,
        )
        json_data = hf.set_funcable_schedule(
            json_data,
            function_index=2,
            time_intervals=[20, 10],
            condvals=[1, 0],
            time_offset=0,
            schedule_name="alternating_gains",
        )
        hf.write_worm_json(outputFolderName, json_data)


if doOrig:
    run(**args)

if doNML:
    regenerate_run(folder=outputFolderName, doMuscles=False)

    args["inputFolderName"] = outputFolderName
    args["outputFolderName"] = outputFolderName + "_nml"
    args["doNML"] = True
    args["reRand"] = False
    run(**args)

if doMuscles:
    regenerate_run(folder=outputFolderName, doMuscles=True)

    args["inputFolderName"] = outputFolderName
    args["outputFolderName"] = outputFolderName + "_nml_musc"
    args["doNML"] = True
    args["reRand"] = False
    args["doMuscSim"] = True
    run(**args)
