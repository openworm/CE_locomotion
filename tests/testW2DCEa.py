from worm2d.runner import run
from worm2d.neuroml.regenerate import run as regenerate_run

output_folder = "../testruns/W2DCEa/run"
output_folder_nml = "../testruns/W2DCEa/nml"

run(
    simduration=30,
    simtransient=0,
    popSize=96,
    RandSeed=1233,
    modelName="W2DCE",
    modelFolder="Worm2D",
    outputFolderName=output_folder,
    doEvol=True,
    overwrite=True,
    checkPointInterval=5,
    doOrigMuscInput=True,
    evo_type="EvoCE",
    doTestRun=False,
    SRZeroGainsType=1,
    doReverse=0,
    fitType=0,
    AvgSpeed=0.0001,
    inputInd=2,
    debug=False,
)

regenerate_run(folder=output_folder, doMuscles=False)

run(
    simduration=30,
    simtransient=0,
    popSize=96,
    RandSeed=1233,
    modelName="W2DCE",
    modelFolder="Worm2D",
    outputFolderName=output_folder_nml,
    inputFolderName=output_folder,
    doEvol=False,
    overwrite=True,
    doNML=True,
    checkPointInterval=5,
    doOrigMuscInput=True,
    evo_type="EvoCE",
    doTestRun=False,
    SRZeroGainsType=1,
    doReverse=0,
    fitType=0,
    AvgSpeed=0.0001,
    inputInd=2,
    debug=False,
)
