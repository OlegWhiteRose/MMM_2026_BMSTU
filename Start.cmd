@echo off
setlocal EnableExtensions DisableDelayedExpansion
chcp 65001 >nul
title Jupyter Notebook - Server Model
set "MODEL_HOME=%LOCALAPPDATA%\SysoevServerModel"
set "MODEL_APP=%MODEL_HOME%\runtime-v1.0.exe"
set "MODEL_URL=https://github.com/OlegWhiteRose/MMM_2026_BMSTU/releases/download/v1.0-jupyter/ServerModel.exe"
set "MODEL_HASH=9D4564CAD2962A0491331D93588538C1F30E89940CA31C0CB32B9390687430BC"
echo Подготовка Jupyter Notebook...
powershell.exe -NoLogo -NoProfile -NonInteractive -Command "$ErrorActionPreference='Stop'; $ProgressPreference='SilentlyContinue'; function ReadModelHash($path){$h=[Security.Cryptography.SHA256]::Create();$f=[IO.File]::OpenRead($path);try{return [BitConverter]::ToString($h.ComputeHash($f)).Replace('-','')}finally{$f.Dispose();$h.Dispose()}}; $dst=$env:MODEL_APP; [IO.Directory]::CreateDirectory($env:MODEL_HOME) | Out-Null; if((Test-Path -LiteralPath $dst) -and ((ReadModelHash $dst) -eq $env:MODEL_HASH)){exit 0}; Write-Host 'Загрузка Python, Jupyter и модели с GitHub (119 МБ)...'; $tmp=$dst+'.'+[guid]::NewGuid().ToString('N')+'.download'; try { [Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12; if(Test-Path -LiteralPath ($env:SystemRoot+'\System32\curl.exe')){ & ($env:SystemRoot+'\System32\curl.exe') -fL --progress-bar --connect-timeout 20 --max-time 3600 --retry 2 -o $tmp $env:MODEL_URL; if($LASTEXITCODE -ne 0){throw 'Download failed'} } else { (New-Object Net.WebClient).DownloadFile($env:MODEL_URL,$tmp) }; if((ReadModelHash $tmp) -ne $env:MODEL_HASH){throw 'SHA256 mismatch'}; Move-Item -LiteralPath $tmp -Destination $dst -Force } finally {if(Test-Path -LiteralPath $tmp){Remove-Item -LiteralPath $tmp}}"
if errorlevel 1 goto fail
if /i "%~1"=="--check" (
    "%MODEL_APP%" --check
) else (
    "%MODEL_APP%"
)
if errorlevel 1 goto fail
exit /b 0
:fail
echo Не удалось запустить модель. Проверьте доступ к GitHub и свободное место на диске.
if /i not "%~1"=="--check" pause
exit /b 1
