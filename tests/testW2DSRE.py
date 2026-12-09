from worm2d.runner import run
from worm2d.neuroml.regenerate import run as regenerate_run


doOrig = True
doNML = False
doMuscles = False

outputFolderName = "../testruns/W2DSRE/run"

args = dict(
    duration=24,
    transient=8,
    simduration=20,
    simtransient=0,
    maxGens=10,
    popSize=10,
    modelName="W2DSR",
    modelFolder="Worm2D",
    inputFolderName="../testruns/W2DCEs/run",
    outputFolderName=outputFolderName,
    reRand=False,
    doTestRun=True,
    doOrigMuscInput=False,
    doOrigSRInput=False,
    overwrite=True,
    doCPT=True,
    checkPointInterval=5,
    evo_type="EvoCE",
    doEvol=True,
    doLegacy=False,
    randomInitialState=True,
    SRZeroGainsType=1,
    debug=True,
    RandSeed=1233,
    avg_speed=0.00022,
)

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
