from worm2d.runner import run
from worm2d.neuroml.regenerate import run as regenerate_run


doOrig = True
doNML = True
doMuscles = True

inputFolderName = "../testruns/izq_sim_W2D21/run/103"
outputFolderName = "../testruns/W2DSR21/run"

args = dict(
    simduration=60,
    simtransient=50,
    modelName="W2DSR",
    modelFolder="Worm2D",
    inputFolderName=inputFolderName,
    outputFolderName=outputFolderName,
    reRand=True,
    doTestRun=True,
    doOrigMuscInput=False,
    doOrigSRInput=True,
    modifyJson=False,
    debug=True,
)

if doOrig:
    run(**args)

if doNML:
    regenerate_run(folder=outputFolderName, doMuscles=False)

    args["inputFolderName"] = outputFolderName
    args["outputFolderName"] = "../testruns/W2DSR21/nml"
    args["doNML"] = True
    args["reRand"] = False
    run(**args)

if doMuscles:
    regenerate_run(folder=outputFolderName, doMuscles=True)

    args["inputFolderName"] = outputFolderName
    args["outputFolderName"] = "../testruns/W2DSR21/nml_musc"
    args["doNML"] = True
    args["reRand"] = False
    args["doMuscSim"] = True
    run(**args)
