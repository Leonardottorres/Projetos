AUTOMAÇÃO 1 — MIGRAÇÃO FIREBIRD 2.5.2 → FIREBIRD 4.0
=========================================================

FINALIDADE
----------
Automatizar uma migração básica de uma base Firebird 2.5.2 para o Firebird 4.0
utilizando backup (.fbk) e restore (.fdb).

ATENÇÃO
-------
Este código é uma reconstrução funcional baseada na automação que você havia
mencionado anteriormente. Não é possível garantir que seja o código original.

REQUISITOS
----------
- Firebird 2.5.2 instalado
- Firebird 4.0 instalado
- Permissão para executar o gbak
- Backup da base original
- Espaço em disco suficiente

CÓDIGO — PowerShell
-------------------

$ErrorActionPreference = "Stop"

# Configurações
$Database25 = "C:\Firebird\data\base_original.fdb"
$BackupFile = "C:\Firebird\backup\base_migracao.fbk"
$Database40 = "C:\Firebird\data\base_firebird40.fdb"

$Gbak25 = "C:\Program Files\Firebird\Firebird_2_5\bin\gbak.exe"
$Gbak40 = "C:\Program Files\Firebird\Firebird_4_0\gbak.exe"

$User = "SYSDBA"
$Password = "masterkey"

Write-Host "=========================================="
Write-Host " MIGRAÇÃO FIREBIRD 2.5.2 -> FIREBIRD 4.0"
Write-Host "=========================================="

if (!(Test-Path $Database25)) {
    Write-Host "ERRO: Banco de origem não encontrado."
    exit 1
}

if (!(Test-Path $Gbak25)) {
    Write-Host "ERRO: GBAK do Firebird 2.5.2 não encontrado."
    exit 1
}

if (!(Test-Path $Gbak40)) {
    Write-Host "ERRO: GBAK do Firebird 4.0 não encontrado."
    exit 1
}

$BackupDirectory = Split-Path $BackupFile

if (!(Test-Path $BackupDirectory)) {
    New-Item -ItemType Directory -Path $BackupDirectory | Out-Null
}

Write-Host "[1/3] Criando backup da base Firebird 2.5.2..."

& $Gbak25 `
    -b `
    -v `
    -user $User `
    -password $Password `
    $Database25 `
    $BackupFile

if ($LASTEXITCODE -ne 0) {
    Write-Host "ERRO durante a criação do backup."
    exit 1
}

Write-Host "[2/3] Restaurando backup utilizando Firebird 4.0..."

if (Test-Path $Database40) {
    Remove-Item $Database40 -Force
}

& $Gbak40 `
    -c `
    -v `
    -user $User `
    -password $Password `
    $BackupFile `
    $Database40

if ($LASTEXITCODE -ne 0) {
    Write-Host "ERRO durante o restore."
    exit 1
}

Write-Host "[3/3] Validando arquivo restaurado..."

if (!(Test-Path $Database40)) {
    Write-Host "ERRO: Banco Firebird 4.0 não foi criado."
    exit 1
}

Write-Host ""
Write-Host "Migração concluída com sucesso."
Write-Host "Banco criado em: $Database40"
