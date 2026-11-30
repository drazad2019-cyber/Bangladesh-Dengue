$ErrorActionPreference = 'Stop'
$Here = $PSScriptRoot
$Source = 'E:\Dengue'
New-Item -ItemType Directory -Force -Path (Join-Path $Here 'figures'), (Join-Path $Here 'tables') | Out-Null
Copy-Item "$Source\Publication_Figures\*.pdf" (Join-Path $Here 'figures') -Force
Copy-Item "$Source\Publication_Tables\*" (Join-Path $Here 'tables') -Force
Write-Host 'Local figure PDFs and tables copied. No analysis was run.'
