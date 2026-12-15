$ErrorActionPreference = 'Stop'
$env:PYTHONPATH = Join-Path $PWD 'src'
python -m unittest discover -s tests -v
if ($LASTEXITCODE -ne 0) { throw 'Unit tests failed' }
node tests/test_client.js
if ($LASTEXITCODE -ne 0) { throw 'Transport tests failed' }
node tests/test_panel.js
if ($LASTEXITCODE -ne 0) { throw 'Panel tests failed' }
python -m PyInstaller --noconfirm --onedir --console --name SpotifyPalmHelper --paths src --collect-all mediapipe --collect-all pycaw --collect-submodules winrt --hidden-import comtypes.client._generate launcher.py
if ($LASTEXITCODE -ne 0) { throw 'Build failed' }
$exe = Join-Path $PWD 'dist/SpotifyPalmHelper/SpotifyPalmHelper.exe'
& $exe --self-test-output packaged-self-test.json
if ($LASTEXITCODE -ne 0) { throw 'Packaged model/import test failed' }
python scripts/smoke_helper.py $exe
if ($LASTEXITCODE -ne 0) { throw 'Helper lifecycle test failed' }
$package = 'release/SpotifyPalm-Windows-x64'
New-Item -ItemType Directory -Force $package | Out-Null
Copy-Item panel "$package/panel" -Recurse
New-Item -ItemType Directory -Force "$package/panel/bin" | Out-Null
Copy-Item dist/SpotifyPalmHelper "$package/panel/bin/SpotifyPalmHelper" -Recurse
Copy-Item README.md,LICENSE,Install.cmd,packaged-self-test.json $package
Copy-Item docs "$package/docs" -Recurse
python -m piplicenses --with-license-file --format=json --output-file "$package/THIRD-PARTY-LICENSES.json"
if ($LASTEXITCODE -ne 0) { throw 'License inventory failed' }
python scripts/collect_licenses.py "$package/THIRD-PARTY-NOTICES"
if ($LASTEXITCODE -ne 0) { throw 'License collection failed' }
python -m pip freeze | Out-File "$package/BUILD-DEPENDENCIES.txt" -Encoding utf8
Compress-Archive -Path $package -DestinationPath 'release/SpotifyPalm-Windows-x64.zip'
(Get-FileHash 'release/SpotifyPalm-Windows-x64.zip' -Algorithm SHA256).Hash.ToLower() + '  SpotifyPalm-Windows-x64.zip' | Out-File 'release/SHA256SUMS.txt' -Encoding ascii
