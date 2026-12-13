from worm2d.runner import run

run(
    simduration=30,
    simtransient=0,
    popSize=96,
    RandSeed=1233,
    modelName="W2DCE",
    modelFolder="Worm2D",
    outputFolderName="../testruns/W2DCEanm/run",
    doEvol=True,
    overwrite=True,
    checkPointInterval=5,
    doOrigMuscInput=False,
    doOrigSRInput=True,
    evo_type="EvoCE",
    doTestRun=False,
    SRZeroGainsType=1,
    doReverse=0,
    fitType=0,
    AvgSpeed=0.0001,
    inputInd=2,
    debug=False,
)
