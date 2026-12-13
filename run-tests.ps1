$ErrorActionPreference = 'Stop'
$PythonCommand = 'py'
& $PythonCommand -3.12 -m unittest discover -s task-03-containers-kubernetes-ha\tests -v
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $PythonCommand -3.12 -m unittest discover -s task-04-eks-node-patching\tests -v
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $PythonCommand -3.12 -m unittest discover -s task-06-ai-ops-prototype\tests -v
exit $LASTEXITCODE
