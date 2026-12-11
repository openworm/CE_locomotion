from worm2d.runner import run
from worm2d.neuroml.regenerate import run as regenerate_run


doOrig = True
doNML = False
doMuscles = False

outputFolderName = "../testruns/W2DSR18E/run"

args = dict(
    duration=50,
    transient=10,
    simduration=100,
    simtransient=0,
    maxGens=10,
    popSize=20,
    modelName="W2DSR",
    modelFolder="Worm2D",
    inputFolderName="../testruns/W2D18gen/run",
    outputFolderName=outputFolderName,
    doEvol=True,
    reRand=False,
    doTestRun=True,
    doOrigMuscInput=False,
    doOrigSRInput=False,
    evo_type="Evo18",
    overwrite=True,
    doCPT=True,
    checkPointInterval=5,
    randomInitialState=False,
    doLegacy=False,
    debug=True,
    RandSeed=929921,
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


""" run(
    simduration=30,
    simtransient=0,
    modelName="W2DSR",
    modelFolder="Worm2D",
    inputFolderName="../testruns/exW2D18gen",
    outputFolderName="../testruns/exW2DSR18",
    reRand=True,
    doTestRun=True,
    doOrigMuscInput=False,
)
 """
