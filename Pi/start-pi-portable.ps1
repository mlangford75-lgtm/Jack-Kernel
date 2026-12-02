<#
.SYNOPSIS
Launch an isolated stock Pi session using Jack's bundled extensions.
.DESCRIPTION
Clean-test launcher. Does not install packages or copy extensions into Pi.
Jack must already be running. Use its exact runtime ID and virtual model ID.
For a controlled worker, Jack and Pi must share the explicit bridge identity,
credential and registry directory before either is started.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidateNotNullOrEmpty()]
    [string]$JackRuntimeId,

    [ValidateNotNullOrEmpty()]
    [string]$Model = 'jack-kernel',

    [string]$Workspace = (Get-Location).Path,

    [string]$JackRuntimeRegistryDir = '',

    [string]$PiExecutable = '',

    [switch]$Worker,

    [string]$BridgeId = '',

    [ValidateRange(0,65535)]
    [int]$ControlPort = 0,

    [string]$RegistryDir = ''
)

$ErrorActionPreference = 'Stop'

# Use only executable commands, not aliases/functions in the user's profile.
# On Windows prefer the npm command shim rather than the PowerShell shim.
$Pi = $null
if ($PiExecutable) {
    $Pi = Get-Command -Name $PiExecutable -CommandType Application -ErrorAction Stop
}
if (-not $Pi -and $env:OS -eq 'Windows_NT') {
    $Pi = Get-Command pi.cmd -CommandType Application -ErrorAction SilentlyContinue
    if (-not $Pi) {
        $Pi = Get-Command pi.exe -CommandType Application -ErrorAction SilentlyContinue
    }
}
if (-not $Pi) {
    $Pi = Get-Command pi -CommandType Application -ErrorAction SilentlyContinue
}
if (-not $Pi) {
    throw 'Stock Pi was not found on PATH. Install Pi separately, without Jack extensions.'
}
$Pi = @($Pi)[0]
$Provider = Join-Path $PSScriptRoot 'jack-kernel.ts'
$Bridge = Join-Path $PSScriptRoot 'pi-control-bridge.ts'
if (-not (Test-Path -LiteralPath $Provider -PathType Leaf)) {
    throw 'The bundled Jack provider extension is missing.'
}
$Work = (Resolve-Path -LiteralPath $Workspace).ProviderPath
if (-not (Test-Path -LiteralPath $Work -PathType Container)) {
    throw 'Workspace must be an existing directory.'
}

if ($Worker) {
    if (-not (Test-Path -LiteralPath $Bridge -PathType Leaf)) {
        throw 'The bundled Jack worker bridge extension is missing.'
    }
    if ([string]::IsNullOrWhiteSpace($BridgeId) -or
        [string]::IsNullOrWhiteSpace($RegistryDir) -or
        [string]::IsNullOrWhiteSpace($env:JACK_PI_CONTROL_TOKEN)) {
        throw 'Worker mode requires explicit BridgeId, RegistryDir and JACK_PI_CONTROL_TOKEN shared with the running Jack runtime.'
    }
    if ($BridgeId -notmatch '^[A-Za-z0-9._-]{1,96}$') {
        throw 'Invalid worker bridge identity.'
    }
    $RegistryDir = [System.IO.Path]::GetFullPath($RegistryDir)
}

# Keep launch arguments deterministic. Do not use Invoke-Expression, shell
# interpolation, arbitrary pass-through flags, or API tokens on the command line.
$SessionRoot = Join-Path ([System.IO.Path]::GetTempPath()) ('jack-pi-' + [guid]::NewGuid().ToString('N'))
$AgentDir = Join-Path $SessionRoot 'agent'
$Saved = @{}
$LocationPushed = $false
$ExitCode = 1

function Set-SessionEnvironment([string]$Name, [AllowNull()][string]$Value) {
    if (-not $Saved.ContainsKey($Name)) {
        $Saved[$Name] = [Environment]::GetEnvironmentVariable($Name, 'Process')
    }
    [Environment]::SetEnvironmentVariable($Name, $Value, 'Process')
}

try {
    New-Item -ItemType Directory -Path $SessionRoot -ErrorAction Stop | Out-Null
    New-Item -ItemType Directory -Path $AgentDir -ErrorAction Stop | Out-Null
    Set-SessionEnvironment 'JACK_PI_MANAGED_LOCAL' '1'
    Set-SessionEnvironment 'PI_CODING_AGENT_DIR' $AgentDir
    Set-SessionEnvironment 'PI_CODING_AGENT_SESSION_DIR' (Join-Path $AgentDir 'sessions')
    # The explicit path is intentionally absent: no legacy provider or worker
    # credential/configuration may be silently inherited from ~/.pi.
    Set-SessionEnvironment 'JACK_PI_CONTROL_CONFIG' (Join-Path $SessionRoot 'jack-kernel.json')
    Set-SessionEnvironment 'JACK_PI_JACK_RUNTIME_ID' $JackRuntimeId
    Set-SessionEnvironment 'JACK_PI_JACK_URL' $null
    if (-not [string]::IsNullOrWhiteSpace($JackRuntimeRegistryDir)) {
        Set-SessionEnvironment 'JACK_PI_JACK_RUNTIME_REGISTRY_DIR' ([System.IO.Path]::GetFullPath($JackRuntimeRegistryDir))
    }
    # Preserve an explicit provider credential; do not borrow a legacy Pi
    # config credential. The operator may supply JACK_PI_JACK_TOKEN in env.
    $PiArgs = @('--no-extensions', '--no-mcp', '-e', $Provider, '--no-session',
                '--provider', 'jack-kernel', '--model', $Model,
                '--models', 'jack-kernel/*')
    if ($Worker) {
        Set-SessionEnvironment 'JACK_PI_CONTROL_BRIDGE_ID' $BridgeId
        Set-SessionEnvironment 'JACK_PI_CONTROL_PORT' ([string]$ControlPort)
        Set-SessionEnvironment 'JACK_PI_CONTROL_PORT_FALLBACK' '1'
        Set-SessionEnvironment 'JACK_PI_CONTROL_REGISTRY_DIR' $RegistryDir
        $PiArgs += @('-e', $Bridge)
    }
    else {
        # This interactive provider connection grants no private worker control.
        Set-SessionEnvironment 'JACK_PI_CONTROL_TOKEN' $null
        Set-SessionEnvironment 'JACK_PI_CONTROL_BRIDGE_ID' $null
    }

    Write-Host 'Starting stock Pi with session-local Jack integration.'
    Write-Host "  Jack runtime: $JackRuntimeId"
    Write-Host "  Jack model:   $Model"
    Write-Host "  Workspace:    $Work"
    Write-Host "  Worker mode:  $([bool]$Worker)"
    Write-Host '  Pi user configuration: isolated; no extension installation.'
    Push-Location -LiteralPath $Work
    $LocationPushed = $true
    & $Pi.Source @PiArgs
    $ExitCode = $LASTEXITCODE
}
finally {
    if ($LocationPushed) { Pop-Location }
    foreach ($Name in $Saved.Keys) {
        [Environment]::SetEnvironmentVariable($Name, $Saved[$Name], 'Process')
    }
    # Remove only this launcher's unique temporary configuration, never the
    # existing Pi home, shared bridge registry, or working directory.
    if (Test-Path -LiteralPath $SessionRoot -PathType Container) {
        Remove-Item -LiteralPath $SessionRoot -Recurse -Force -ErrorAction SilentlyContinue
    }
}
exit $ExitCode
