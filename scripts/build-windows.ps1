$ErrorActionPreference = 'Stop'
$version = $env:RELEASE_VERSION
$root = (Get-Location).Path
$src = Join-Path $root 'src/waitsowi'
$build = Join-Path $root 'build-windows'
New-Item -ItemType Directory -Force $build, "$root/unsigned" | Out-Null
Push-Location $src
try {
  uv run --locked python -m nuitka --mode=standalone --enable-plugin=tk-inter `
    --include-package-data=customtkinter --include-package-data=matplotlib `
    --include-data-dir=help_docs=help_docs --include-plugin-directory=plugins --include-raw-dir=plugins=plugins `
    --include-module=matplotlib.backends.backend_tkagg --include-package=h5py --include-package=wfdb `
    --product-name=Waitsowi "--product-version=$version" "--file-version=$version" `
    --windows-console-mode=disable --msvc=latest --assume-yes-for-downloads --jobs=2 `
    "--output-dir=$build" --output-filename=Waitsowi.exe main.py
  if ($LASTEXITCODE) { throw 'Nuitka failed' }
} finally { Pop-Location }
$exe = Join-Path $build 'main.dist/Waitsowi.exe'
if (!(Test-Path $exe)) { throw 'Executable missing' }
$p = Start-Process $exe -ArgumentList '--release-self-test' -Wait -PassThru
if ($p.ExitCode -ne 0) { throw 'Plugin self-test failed' }
foreach ($name in @('LICENSE','THIRD_PARTY_LICENSES.txt')) {
  if (Test-Path "$root/$name") { Copy-Item "$root/$name" "$build/main.dist/" }
}
$iscc = @("${env:ProgramFiles(x86)}/Inno Setup 6/ISCC.exe", "$env:ProgramFiles/Inno Setup 6/ISCC.exe") | Where-Object { Test-Path $_ } | Select-Object -First 1
if (!$iscc) { throw 'Inno Setup 6 missing' }
& $iscc "/DAppVersion=$version" "/DBuildDir=$build/main.dist" "/O$root/unsigned" "$root/packaging/waitsowi.iss"
if ($LASTEXITCODE) { throw 'Inno Setup failed' }
