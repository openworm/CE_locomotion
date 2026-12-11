from worm2d.runner import run
from worm2d.neuroml.regenerate import run as regenerate_run


doOrig = True
doNML = False
doMuscles = False

inputFolderName = "../testruns/izq_sim_W2D21/run/103"
outputFolderName = "../testruns/W2D21E/run"

# sre - states minus bias before and after init.
# sre - states become minus bias on first gen, on later gens they stay the same although bias changes
# me + legacy - before init states are zero, after init minus bias
# me - legacy - before init states are zero, after init still zero

args = dict(
    simduration=50,
    simtransient=0,
    duration=40,
    transient=10,
    maxGens=5,
    popSize=5,
    RandSeed=292,
    modelName="W2D21",
    modelFolder="Worm2D",
    inputFolderName=inputFolderName,
    outputFolderName=outputFolderName,
    reRand=False,
    doTestRun=True,
    doOrigMuscInput=False,
    doOrigSRInput=True,
    modifyJson=False,
    doEvol=True,
    checkPointInterval=5,
    evo_type="Evo21",
    SimStepSize=0.01,
    SimSkipSteps=4,
    randomInitialState=False,
    doLegacy=False,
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
