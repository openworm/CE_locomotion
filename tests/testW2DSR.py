from worm2d.runner import run
from worm2d.neuroml.regenerate import run as regenerate_run


doOrig = True
doNML = True
doMuscles = True

outputFolderName = "../testruns/W2DSR/run"

args = dict(
    simduration=20,
    simtransient=0,
    RandSeed=655117,
    modelName="W2DSR",
    modelFolder="Worm2D",
    inputFolderName="../testruns/W2DCE/run",
    outputFolderName=outputFolderName,
    reRand=False,
    doTestRun=True,
    doOrigMuscInput=False,
    doOrigSRInput=False,
    # SRZeroGainsType=1,
)

if doOrig:
    run(**args)

if doNML:
    regenerate_run(folder=outputFolderName, doMuscles=False)

    args["inputFolderName"] = outputFolderName
    args["outputFolderName"] = "../testruns/W2DSR/nml"
    args["doNML"] = True
    args["reRand"] = False
    run(**args)

if doMuscles:
    regenerate_run(folder=outputFolderName, doMuscles=True)

    args["inputFolderName"] = outputFolderName
    args["outputFolderName"] = "../testruns/W2DSR/nml_musc"
    args["doNML"] = True
    args["reRand"] = False
    args["doMuscSim"] = True
    run(**args)
