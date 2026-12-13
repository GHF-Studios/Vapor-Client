@echo off
REM Vapor managed launcher
setlocal EnableExtensions
chcp 65001 >nul

set "TARGET=x86_64-pc-windows-gnullvm"
set "SCRIPT_DIR=%~dp0"
for %%I in ("%SCRIPT_DIR%..") do set "STEAM_ROOT=%%~fI"

if defined VAPOR_ROOT goto validate_explicit_vapor_root
set "VAPOR_ROOT=%SCRIPT_DIR%"
goto resolve_vapor_root

:validate_explicit_vapor_root
set "VAPOR_ROOT=%VAPOR_ROOT:/=\%"
call :vapor_root_marker_valid
if not errorlevel 1 goto vapor_root_found
goto vapor_root_missing

:resolve_vapor_root
call :vapor_root_marker_valid
if not errorlevel 1 goto vapor_root_found
for %%I in ("%VAPOR_ROOT%\..") do set "VAPOR_ROOT_PARENT=%%~fI"
if /I "%VAPOR_ROOT_PARENT%"=="%VAPOR_ROOT%" goto try_registered_vapor_root
set "VAPOR_ROOT=%VAPOR_ROOT_PARENT%"
goto resolve_vapor_root

:try_registered_vapor_root
if not defined USERPROFILE goto vapor_root_missing
set "ROOT_POINTER=%USERPROFILE%\.vapor-root"
powershell -NoProfile -NonInteractive -Command "$p = Join-Path $env:USERPROFILE '.vapor-root'; try { $i = Get-Item -LiteralPath $p -Force -ErrorAction Stop; if ($i.PSIsContainer -or ($i.Attributes -band [IO.FileAttributes]::ReparsePoint) -or [IO.File]::ReadAllLines($p).Length -ne 1) { exit 1 } } catch { exit 1 }" >nul 2>nul
if errorlevel 1 goto vapor_root_missing
set "VAPOR_ROOT="
set /p "VAPOR_ROOT=" < "%ROOT_POINTER%"
if not defined VAPOR_ROOT goto vapor_root_missing
call :vapor_root_marker_valid
if errorlevel 1 goto vapor_root_missing
goto vapor_root_found

:vapor_root_marker_valid
powershell -NoProfile -NonInteractive -Command "$r = $env:VAPOR_ROOT; if (-not [IO.Path]::IsPathRooted($r)) { exit 1 }; try { $root = Get-Item -LiteralPath $r -Force -ErrorAction Stop; if (-not $root.PSIsContainer -or ($root.Attributes -band [IO.FileAttributes]::ReparsePoint)) { exit 1 }; $p = Join-Path $r 'Vapor-Root.toml'; $marker = Get-Item -LiteralPath $p -Force -ErrorAction Stop; if ($marker.PSIsContainer -or ($marker.Attributes -band [IO.FileAttributes]::ReparsePoint)) { exit 1 }; $t = Get-Item -LiteralPath (Join-Path $r 'tmp') -Force -ErrorAction Stop; if (-not $t.PSIsContainer -or ($t.Attributes -band [IO.FileAttributes]::ReparsePoint)) { exit 1 }; $s = [IO.File]::ReadAllText($p); $expected = 'schema = 1' + [char]10 + [char]10 + '[vapor]' + [char]10 + 'id = ' + [char]34 + 'ghf-studios/vapor-root' + [char]34 + [char]10; if ([string]::Equals($s, $expected, [StringComparison]::Ordinal)) { exit 0 } } catch {}; exit 1" >nul 2>nul
exit /b %ERRORLEVEL%

:vapor_root_child_chain_valid
powershell -NoProfile -NonInteractive -Command "$r = [IO.Path]::GetFullPath($env:VAPOR_ROOT).TrimEnd('\'); $p = [IO.Path]::GetFullPath($env:VAPOR_CHECK_PATH); $prefix = $r + '\'; if (-not $p.StartsWith($prefix, [StringComparison]::OrdinalIgnoreCase)) { exit 1 }; $current = $r; foreach ($part in $p.Substring($prefix.Length).Split([char]92)) { $current = Join-Path $current $part; $parent = Split-Path -Parent $current; $leaf = Split-Path -Leaf $current; try { $item = Get-ChildItem -LiteralPath $parent -Force -ErrorAction Stop | Where-Object { [string]::Equals($_.Name, $leaf, [StringComparison]::OrdinalIgnoreCase) } | Select-Object -First 1 } catch { exit 1 }; if ($null -eq $item) { break }; if (-not $item.PSIsContainer -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)) { exit 1 } }; exit 0" >nul 2>nul
exit /b %ERRORLEVEL%

:vapor_root_file_valid
powershell -NoProfile -NonInteractive -Command "$r = [IO.Path]::GetFullPath($env:VAPOR_ROOT).TrimEnd('\'); $p = [IO.Path]::GetFullPath($env:VAPOR_CHECK_PATH); $prefix = $r + '\'; if (-not $p.StartsWith($prefix, [StringComparison]::OrdinalIgnoreCase)) { exit 1 }; try { $item = Get-Item -LiteralPath $p -Force -ErrorAction Stop; if ($item.PSIsContainer -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)) { exit 1 }; exit 0 } catch { exit 1 }" >nul 2>nul
exit /b %ERRORLEVEL%

:vapor_root_found
set "VAPOR_ROOT=%VAPOR_ROOT:/=\%"
set "VAPOR_DATA_HOME=%VAPOR_ROOT%"
set "TMPDIR=%VAPOR_ROOT%\tmp"
set "TEMP=%VAPOR_ROOT%\tmp"
set "TMP=%VAPOR_ROOT%\tmp"
goto vapor_root_resolved

:vapor_root_missing
set "VAPOR_ROOT="
set "VAPOR_DATA_HOME="
set "ROOT_MISSING_TARGET=%~1"
if /I "%ROOT_MISSING_TARGET%"=="--hold" set "ROOT_MISSING_TARGET=%~2"
if /I "%ROOT_MISSING_TARGET%"=="installer" goto vapor_root_missing_installer
if /I "%ROOT_MISSING_TARGET%"=="vapor-installer" goto vapor_root_missing_installer
if not exist "%STEAM_ROOT%\bin\%TARGET%\vapor-entrypoint.exe" goto vapor_root_missing_no_entrypoint
"%STEAM_ROOT%\bin\%TARGET%\vapor-entrypoint.exe" chooser
exit /b %ERRORLEVEL%

:vapor_root_missing_no_entrypoint
echo error: Vapor root is not selected; launch Vapor setup to choose a root. 1>&2
exit /b 9009

:vapor_root_missing_installer
set "ROOT_MISSING_TARGET="
goto vapor_root_resolved

:vapor_root_resolved

set "APP_ROOT="
set "APP_ROOT_IS_SELECTED=0"
set "ACTIVE_VERSION_FILE=%VAPOR_ROOT%\apps\vapor\active.version"
if defined VAPOR_DATA_HOME (
    set "VAPOR_CHECK_PATH=%VAPOR_ROOT%\apps\vapor"
    call :vapor_root_child_chain_valid
    if errorlevel 1 goto vapor_root_release_invalid
    set "VAPOR_CHECK_PATH=%ACTIVE_VERSION_FILE%"
    call :vapor_root_optional_file_valid
    if errorlevel 1 goto vapor_root_release_invalid
)
if defined VAPOR_DATA_HOME if exist "%ACTIVE_VERSION_FILE%" (
    set "VAPOR_CHECK_PATH=%ACTIVE_VERSION_FILE%"
    call :vapor_root_file_valid
    if errorlevel 1 goto vapor_root_release_invalid
    powershell -NoProfile -NonInteractive -Command "$s = [IO.File]::ReadAllText($env:ACTIVE_VERSION_FILE); if ([regex]::IsMatch($s, '\A[0-9][0-9A-Za-z.+-]*(?:\r?\n)?\z')) { exit 0 }; exit 1" >nul 2>nul
    if errorlevel 1 goto vapor_root_release_invalid
)
if exist "%ACTIVE_VERSION_FILE%" for /f "usebackq delims=" %%V in (`findstr /r /x "[0-9][0-9A-Za-z.+-]*" "%ACTIVE_VERSION_FILE%"`) do set "APP_ROOT=%VAPOR_ROOT%\apps\vapor\releases\%%V"
if defined VAPOR_DATA_HOME if exist "%ACTIVE_VERSION_FILE%" if not defined APP_ROOT goto vapor_root_release_invalid
if defined APP_ROOT set "APP_ROOT_IS_SELECTED=1"
if defined APP_ROOT if not exist "%APP_ROOT%\Vapor-Home.toml" goto vapor_root_release_invalid
if defined APP_ROOT if defined VAPOR_DATA_HOME if "%APP_ROOT_IS_SELECTED%"=="1" (
    set "VAPOR_CHECK_PATH=%APP_ROOT%"
    call :vapor_root_child_chain_valid
    if errorlevel 1 goto vapor_root_release_invalid
    set "VAPOR_CHECK_PATH=%APP_ROOT%\Vapor-Home.toml"
    call :vapor_root_file_valid
    if errorlevel 1 goto vapor_root_release_invalid
)
if defined APP_ROOT if defined VAPOR_DATA_HOME if "%APP_ROOT_IS_SELECTED%"=="1" (
    set "VAPOR_CHECK_PATH=%APP_ROOT%\bin\%TARGET%"
    call :vapor_root_child_chain_valid
    if errorlevel 1 goto vapor_root_release_invalid
)
if defined APP_ROOT set "VAPOR_HOME=%APP_ROOT%"
set "VAPOR=%APP_ROOT%\bin\%TARGET%\vapor.exe"
set "INSTALLER=%APP_ROOT%\bin\%TARGET%\vapor-installer.exe"
set "ENTRYPOINT=%APP_ROOT%\bin\%TARGET%\vapor-entrypoint.exe"
if not "%APP_ROOT_IS_SELECTED%"=="1" if not exist "%INSTALLER%" set "INSTALLER=%STEAM_ROOT%\bin\%TARGET%\vapor-installer.exe"
if not "%APP_ROOT_IS_SELECTED%"=="1" if not exist "%ENTRYPOINT%" set "ENTRYPOINT=%STEAM_ROOT%\bin\%TARGET%\vapor-entrypoint.exe"
if "%APP_ROOT_IS_SELECTED%"=="1" (
    set "VAPOR_CHECK_PATH=%VAPOR%"
    call :vapor_root_file_valid
    if errorlevel 1 goto vapor_root_release_invalid
    set "VAPOR_CHECK_PATH=%INSTALLER%"
    call :vapor_root_file_valid
    if errorlevel 1 goto vapor_root_release_invalid
    set "VAPOR_CHECK_PATH=%ENTRYPOINT%"
    call :vapor_root_file_valid
    if errorlevel 1 goto vapor_root_release_invalid
)
set "LOG_DIR=%VAPOR_DATA_HOME%\logs"
set "LAUNCH_LOG=%LOG_DIR%\launch-wrapper.log"
if defined VAPOR_DATA_HOME (
    set "VAPOR_CHECK_PATH=%VAPOR_ROOT%\logs"
    call :vapor_root_child_chain_valid
    if errorlevel 1 goto vapor_root_logs_invalid
) else (
    set "LOG_DIR="
    set "LAUNCH_LOG="
)
set "HOLD_TERMINAL=0"
if /I "%~1"=="--hold" goto hold_arg
goto launch_target_arg

:hold_arg
set "HOLD_TERMINAL=1"
shift /1

:launch_target_arg
set "LAUNCH_TARGET=%~1"
if "%LAUNCH_TARGET%"=="" goto default_launch_target
shift /1
goto launch_target_ready

:default_launch_target
set "LAUNCH_TARGET=shell"

:launch_target_ready
if not exist "%APP_ROOT%\Vapor-Home.toml" goto missing_vapor
if not exist "%LOG_DIR%" mkdir "%LOG_DIR%" >nul 2>nul
if defined LAUNCH_LOG (
    set "VAPOR_CHECK_PATH=%LAUNCH_LOG%"
    call :vapor_root_optional_file_valid
    if errorlevel 1 goto vapor_root_logs_invalid
)
set "PATH=%APP_ROOT%\bin\%TARGET%;%APP_ROOT%\bin;%PATH%"

set "FORWARD_ARGS="
:collect_args
if "%~1"=="" goto args_done
set "FORWARD_ARGS=%FORWARD_ARGS% ^"%~1^""
shift /1
goto collect_args

:args_done
if defined LAUNCH_LOG >> "%LAUNCH_LOG%" echo [%DATE% %TIME%] vapor-launch: launch_target=%LAUNCH_TARGET% vapor_home="%APP_ROOT%" steam_root="%STEAM_ROOT%" hold=%HOLD_TERMINAL%
pushd "%APP_ROOT%" >nul 2>nul
if errorlevel 1 if defined LAUNCH_LOG >> "%LAUNCH_LOG%" echo [%DATE% %TIME%] vapor-launch: could not change directory to Vapor Home

echo Vapor launch wrapper
echo   launch target: %LAUNCH_TARGET%
echo   Vapor Home: "%APP_ROOT%"
echo   log: "%LAUNCH_LOG%"
echo.

if /I "%LAUNCH_TARGET%"=="installer" goto installer
if /I "%LAUNCH_TARGET%"=="vapor-installer" goto installer
if not exist "%VAPOR%" goto missing_vapor

if /I "%LAUNCH_TARGET%"=="play" goto gui
if /I "%LAUNCH_TARGET%"=="shell" goto shell
if /I "%LAUNCH_TARGET%"=="vapor-shell" goto shell
if /I "%LAUNCH_TARGET%"=="launcher" goto gui
if /I "%LAUNCH_TARGET%"=="studio" goto gui
if /I "%LAUNCH_TARGET%"=="ide" goto gui
if /I "%LAUNCH_TARGET%"=="chooser" goto gui
goto command

:gui
if not exist "%ENTRYPOINT%" goto missing_entrypoint
"%ENTRYPOINT%" "%LAUNCH_TARGET%" %FORWARD_ARGS%
set "STATUS=%ERRORLEVEL%"
goto done

:installer
if not exist "%INSTALLER%" goto missing_installer
if defined FORWARD_ARGS (
    "%INSTALLER%" %FORWARD_ARGS%
) else (
    "%INSTALLER%" install
)
set "STATUS=%ERRORLEVEL%"
goto done

:shell
if not exist "%VAPOR%" goto missing_cli
set "VAPOR_PLAIN_INPUT=1"
"%VAPOR%" %FORWARD_ARGS%
set "STATUS=%ERRORLEVEL%"
set "VAPOR_PLAIN_INPUT="
goto done

:command
if not exist "%VAPOR%" goto missing_cli
"%VAPOR%" "%LAUNCH_TARGET%" %FORWARD_ARGS%
set "STATUS=%ERRORLEVEL%"
goto done

:missing_vapor
if exist "%ENTRYPOINT%" (
    "%ENTRYPOINT%" chooser
    set "STATUS=%ERRORLEVEL%"
    goto done_no_hold_message
)
echo error: Vapor is not installed for this user.
echo Download Vapor from https://vapor.ghf-studios.site/ and then launch this app again.
set "STATUS=9009"
goto done_no_hold_message

:missing_cli
echo error: the Vapor command is missing from Vapor Home.
echo Checked: "%VAPOR%"
echo Repair Vapor from its installer, then try again.
set "STATUS=9009"
goto done

:missing_entrypoint
echo error: the Vapor launch helper is missing.
echo Checked: "%ENTRYPOINT%"
set "STATUS=9009"
goto done

:done
if defined LAUNCH_LOG >> "%LAUNCH_LOG%" echo [%DATE% %TIME%] vapor-launch: exited with status %STATUS%
if not "%HOLD_TERMINAL%"=="1" goto done_no_hold_message
echo.
echo Vapor exited with status %STATUS%.
echo Log: "%LAUNCH_LOG%"
echo Starting an interactive command prompt. Type exit when you are done.
if defined ComSpec (
    "%ComSpec%" /D /K
) else (
    cmd.exe /D /K
)

:done_no_hold_message
popd >nul 2>nul
exit /b %STATUS%

:vapor_root_release_invalid
echo error: the selected Vapor release path escapes the selected root or contains a junction. 1>&2
exit /b 1

:vapor_root_optional_file_valid
powershell -NoProfile -NonInteractive -Command "$r = [IO.Path]::GetFullPath($env:VAPOR_ROOT).TrimEnd('\'); $p = [IO.Path]::GetFullPath($env:VAPOR_CHECK_PATH); $prefix = $r + '\'; if (-not $p.StartsWith($prefix, [StringComparison]::OrdinalIgnoreCase)) { exit 1 }; $parent = Split-Path -Parent $p; if (-not (Test-Path -LiteralPath $parent -PathType Container)) { exit 0 }; $leaf = Split-Path -Leaf $p; try { $parentItem = Get-Item -LiteralPath $parent -Force -ErrorAction Stop; if (-not $parentItem.PSIsContainer -or ($parentItem.Attributes -band [IO.FileAttributes]::ReparsePoint)) { exit 1 }; $item = Get-ChildItem -LiteralPath $parent -Force -ErrorAction Stop | Where-Object { [string]::Equals($_.Name, $leaf, [StringComparison]::OrdinalIgnoreCase) } | Select-Object -First 1 } catch { exit 1 }; if ($null -eq $item) { exit 0 }; if ($item.PSIsContainer -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)) { exit 1 }; exit 0" >nul 2>nul
exit /b %ERRORLEVEL%

:vapor_root_logs_invalid
echo error: the selected Vapor logs path escapes the selected root or contains a junction. 1>&2
exit /b 1
