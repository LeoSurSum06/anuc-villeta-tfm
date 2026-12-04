param([Parameter(Mandatory = $true)][string]$Destino)
$ErrorActionPreference = "Stop"
$lanzador = Join-Path $Destino "lanzar.bat"
if (-not (Test-Path -LiteralPath $lanzador)) { throw "No existe $lanzador" }
$shell = New-Object -ComObject WScript.Shell
$sitios = @([Environment]::GetFolderPath("Desktop"),
            (Join-Path $env:APPDATA "Microsoft\Windows\Start Menu\Programs"))
foreach ($carpeta in $sitios) {
    $ruta = Join-Path $carpeta "Cuaderno de Campo.lnk"
    $acc = $shell.CreateShortcut($ruta)
    $acc.TargetPath = $lanzador
    $acc.WorkingDirectory = $Destino
    $acc.WindowStyle = 7          # ventana minimizada
    $acc.Description = "Cuaderno de Campo: demostracion del TFM (autocuidado y turismo rural)"
    $acc.Save()
    Write-Host "Acceso directo creado en $ruta"
}
