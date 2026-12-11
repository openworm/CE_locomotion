from worm2d.runner import run

run(
    simduration=10,
    simtransient=10,
    duration=50,
    transient=50,
    maxGens=25,
    popSize=78,
    RandSeed=1749493257,
    modelName="CO",
    modelFolder="../legacy/co",
    mainProcessName="main",
    outputFolderName="../testruns/CO/run",
    doEvol=True,
    overwrite=True,
    doOrigMuscInput=True,
    doOrigSRInput=True,
)
