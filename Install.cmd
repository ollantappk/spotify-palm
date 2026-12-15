@echo off
setlocal
chcp 65001 >nul
set "SPOTIFY_PALM_SOURCE=%~dp0panel"
set "SPOTIFY_PALM_TARGET=%APPDATA%\Adobe\CEP\extensions\org.ollantappk.spotify-palm"
echo Spotify Palm 0.1 - prueba para After Effects 25/26 y Windows x64.
echo Cierra After Effects antes de instalar.
echo.
echo Este panel de prueba NO esta firmado. La instalacion activa PlayerDebugMode
 echo para CEP 12 en tu usuario. Eso permite cargar TODOS los paneles CEP 12
 echo sin firma, no solo Spotify Palm. Guarda el valor anterior para restaurarlo.
echo No requiere administrador, no cambia politica PowerShell y no borra archivos.
echo.
choice /C YN /M "Instalar y habilitar paneles de prueba CEP 12? (Y=si, N=no)"
if errorlevel 2 exit /b 0
if exist "%SPOTIFY_PALM_TARGET%" (
  echo Ya existe una instalacion. No se sobrescribio. Consulta docs\INSTALACION.md.
  pause
  exit /b 1
)
if not exist "%SPOTIFY_PALM_SOURCE%\bin\SpotifyPalmHelper\SpotifyPalmHelper.exe" (
  echo Falta el auxiliar. Descarga el ZIP de Releases, no Source code.
  pause
  exit /b 1
)
mkdir "%SPOTIFY_PALM_TARGET%"
xcopy "%SPOTIFY_PALM_SOURCE%\*" "%SPOTIFY_PALM_TARGET%\" /E /I /Q
if errorlevel 1 (
  echo Copia incompleta. No se activo el panel. Conservamos archivos para revision.
  pause
  exit /b 1
)
powershell.exe -NoProfile -Command "$ErrorActionPreference='Stop'; $key='HKCU:\Software\Adobe\CSXS.12'; $previous=Get-ItemProperty -LiteralPath $key -Name PlayerDebugMode -ErrorAction SilentlyContinue; @{existed=($null -ne $previous); value=$previous.PlayerDebugMode} | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $env:SPOTIFY_PALM_TARGET 'previous-debug-mode.json') -Encoding UTF8; if (-not (Test-Path -LiteralPath $key)) { New-Item -Path $key -Force | Out-Null }; New-ItemProperty -LiteralPath $key -Name PlayerDebugMode -PropertyType String -Value '1' -Force | Out-Null"
if errorlevel 1 (
  echo No se pudo activar CEP 12. Consulta docs\INSTALACION.md.
  pause
  exit /b 1
)
echo.
echo Instalado. Abre AE: Ventana ^> Extensiones ^> Spotify Palm.
echo Camara apagada al inicio. Consulta README.md y docs\PRUEBA-WINDOWS.md.
pause
