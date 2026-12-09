from worm2d.runner import run
from worm2d.neuroml.regenerate import run as regenerate_run

import json
import worm2d.helper_funcs as hf


doOrig = True
doNML = False
doMuscles = False

outputFolderName = "../testruns/W2DSR18srm/run"
inputFolderName = "../testruns/W2D18gen/run"

hf.make_directory(outputFolderName, True, "Output folder for W2DSR18srm")

with open(inputFolderName + "/worm_data_worm.json") as json_file:
    json_data = json.load(json_file)

json_data["stretch_receptor"]["set_direct"]["value"] = True

with open(outputFolderName + "/worm_data_worm.json", "w") as f:
    json.dump(json_data, f)


args = dict(
    simduration=50,
    simtransient=0,
    modelName="W2DSR",
    modelFolder="Worm2D",
    outputFolderName=outputFolderName,
    reRand=True,
    doTestRun=True,
    doOrigMuscInput=False,
    doOrigSRInput=True,
    modifyJson=False,
    debug=True,
    overwrite=True,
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
