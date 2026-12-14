# Build, generate, inspect and (by default) package the synthetic first-playable.
# Requires Windows with Unreal Engine 5.4+, C++ toolchain and Python 3.10+.
[CmdletBinding()]
param(
    [string]$EngineRoot = $env:UE_ENGINE_ROOT,
    [switch]$SkipPackaging
)
Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"
if ($env:OS -ne "Windows_NT") { throw "The Win64 build script requires Windows." }
if ([string]::IsNullOrWhiteSpace($EngineRoot)) {
    throw "Pass -EngineRoot or set the UE_ENGINE_ROOT environment variable."
}
$Repo = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$Project = Join-Path $Repo "unreal\CaliforniaAutoClub.uproject"
$ProjectDir = Split-Path $Project
$EngineRoot = (Resolve-Path $EngineRoot).Path
$Build = Join-Path $EngineRoot "Engine\Build\BatchFiles\Build.bat"
$Editor = Join-Path $EngineRoot "Engine\Binaries\Win64\UnrealEditor-Cmd.exe"
$UAT = Join-Path $EngineRoot "Engine\Build\BatchFiles\RunUAT.bat"
$Setup = Join-Path $PSScriptRoot "setup_highland.py"
$Verify = Join-Path $PSScriptRoot "verify_highland.py"
$PackageDir = Join-Path $ProjectDir "Saved\Packages\Windows"
foreach ($Path in @($Project, $Build, $Editor, $UAT, $Setup, $Verify)) {
    if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) { throw "Missing input: $Path" }
}
if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    throw "Install Python 3.10+ for source validation."
}
function Invoke-Checked {
    param([string]$Stage, [string]$Program, [string[]]$Parameters)
    Write-Host ""
    Write-Host "=== $Stage ==="
    & $Program @Parameters
    if ($LASTEXITCODE -ne 0) {
        throw "$Stage failed (exit $LASTEXITCODE); examine the project Saved/Logs directory."
    }
}
Push-Location $Repo
try {
    Invoke-Checked "Source tests" "python" @("-m","unittest","discover","-s","tests","-v")
    Invoke-Checked "Canonical scene validation" "python" @("tools/build.py","--validate-only")
    Invoke-Checked "Unreal source preflight" "python" @("tools/check_unreal_source.py")
    Invoke-Checked "Compile Editor" $Build @(
        "CaliforniaAutoClubEditor","Win64","Development","-Project=$Project","-WaitMutex","-NoHotReload"
    )
    # Full-Editor script mode (not Python commandlet) is required for level actors.
    Invoke-Checked "Create Highland level/material" $Editor @(
        $Project,"-ExecutePythonScript=$Setup","-unattended","-nosplash",
        "-ScriptErrorsAreFatal","-log"
    )
    Invoke-Checked "Verify editor map/assets and C++ components" $Editor @(
        $Project,"-ExecutePythonScript=$Verify","-unattended","-nosplash",
        "-ScriptErrorsAreFatal","-log"
    )
    foreach ($Path in @("Content\Maps\Highland.umap","Content\PrototypeAssets\M_Stage0.uasset")) {
        if (-not (Test-Path -LiteralPath (Join-Path $ProjectDir $Path))) {
            throw "Unreal Editor did not save generated asset $Path"
        }
    }
    if (-not $SkipPackaging) {
        Invoke-Checked "Package Development Win64" $UAT @(
            "BuildCookRun","-project=$Project","-noP4","-platform=Win64",
            "-clientconfig=Development","-build","-cook","-map=/Game/Maps/Highland",
            "-stage","-pak","-archive","-archivedirectory=$PackageDir"
        )
        $Executables = @(Get-ChildItem -Path $PackageDir -Filter "*.exe" -Recurse -ErrorAction SilentlyContinue)
        if ($Executables.Count -eq 0) { throw "Package reported success but no EXE found below $PackageDir" }
        $Executables | ForEach-Object { Write-Host "Candidate executable: $($_.FullName)" }
    }
    Write-Host "First-playable build stages complete; manual input, driving, collision and performance tests are STILL REQUIRED."
} finally {
    Pop-Location
}
