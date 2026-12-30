# Conversión local bajo demanda. Solo acepta documentos de confianza.
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Motores,
    [string]$Documento
)
$ErrorActionPreference='Stop'
if(-not $Documento){
    Add-Type -AssemblyName System.Windows.Forms
    $dialog=[System.Windows.Forms.OpenFileDialog]::new()
    try{
        $dialog.Title='Selecciona un DOCX o PDF de confianza'
        $dialog.Filter='Documentos (*.docx, *.pdf)|*.docx;*.pdf'
        if ($dialog.ShowDialog() -ne 'OK'){return}
        $Documento=$dialog.FileName
    } finally {$dialog.Dispose()}
}
$inputFile=Get-Item -LiteralPath $Documento
if($inputFile.PSIsContainer -or $inputFile.Extension -notin '.docx','.pdf'){throw 'Elige un archivo DOCX o PDF.'}
if($inputFile.FullName.StartsWith('\\')){throw 'Usa un archivo guardado en tu disco local.'}
$suffix=if ($inputFile.Extension -eq '.docx'){'-exportado.pdf'}else{'-editable.docx'}
$outputFile=Join-Path $inputFile.DirectoryName ($inputFile.BaseName+$suffix)
if(Test-Path -LiteralPath $outputFile){throw 'El resultado ya existe. Renómbralo o elige otra muestra.'}
$tool=Join-Path $PSScriptRoot 'convertir.cjs'
Push-Location -LiteralPath $Motores
try {
    & node.exe $tool $inputFile.FullName
    if($LASTEXITCODE -ne 0){throw 'Falló la conversión. Conserva el original.'}
    $result=Get-Item -LiteralPath $outputFile
    if(-not $result.Length){throw 'El resultado está vacío.'}
    Write-Output $result.FullName
    Write-Output (Get-FileHash -LiteralPath $result.FullName -Algorithm SHA256).Hash
} finally {Pop-Location}
