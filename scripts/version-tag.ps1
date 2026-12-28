<#
    .SYNOPSIS
    Generates a tag from the contents of the VERSION file.
    .DESCRIPTION
    Generates a tag from the contents of the VERSION file.
#>
Push-Location "$PSScriptRoot\.."
$Version = (Get-Content -Path "VERSION")
git.exe tag "v$Version" -m "$Version"
Write-Output "Created tag v$Version"
Pop-Location
