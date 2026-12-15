<#
.SYNOPSIS
Launch normal configured Pi with Jack's selected provider in a separate console.
.DESCRIPTION
Inherits the selected workspace and normal Pi environment. The portable
launcher remains available for isolated qualification and controlled workers.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$PiExecutable,
    [Parameter(Mandatory = $true)]
    [string]$Provider,
    [Parameter(Mandatory = $true)]
    [string]$Model
)
$ErrorActionPreference = 'Stop'
if (-not (Test-Path -LiteralPath $PiExecutable -PathType Leaf)) {
    throw 'The selected Pi executable is unavailable.'
}
if (-not (Test-Path -LiteralPath $Provider -PathType Leaf)) {
    throw 'The selected Jack provider extension is unavailable.'
}
$PiArgs = @('-e', $Provider, '--provider', 'jack-kernel', '--model', $Model)
& $PiExecutable @PiArgs
exit $LASTEXITCODE
