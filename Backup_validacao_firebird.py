AUTOMAÇÃO 3 — BACKUP E VALIDAÇÃO DE BANCO FIREBIRD
=================================================

FINALIDADE
----------
Criar automaticamente backups de uma base Firebird, organizar os arquivos
por data e verificar se o arquivo de backup foi realmente criado.

ATENÇÃO
-------
Esta é uma reconstrução adicional de uma rotina de infraestrutura baseada
nas automações de banco que você havia descrito anteriormente.

CÓDIGO — PowerShell
-------------------

$ErrorActionPreference = "Stop"

# Configurações
$Database = "C:\Firebird\data\producao.fdb"
$BackupDirectory = "C:\Firebird\backup"
$Gbak = "C:\Program Files\Firebird\Firebird_4_0\bin\gbak.exe"

$User = "SYSDBA"
$Password = "masterkey"

$Date = Get-Date -Format "yyyyMMdd_HHmmss"

$BackupFile = Join-Path `
    $BackupDirectory `
    "backup_producao_$Date.fbk"

Write-Host "====================================="
Write-Host " BACKUP AUTOMÁTICO FIREBIRD"
Write-Host "====================================="

# Verifica se o banco existe
if (!(Test-Path $Database)) {
    Write-Host "ERRO: Banco de dados não encontrado."
    exit 1
}

# Verifica se o GBAK existe
if (!(Test-Path $Gbak)) {
    Write-Host "ERRO: GBAK não encontrado."
    exit 1
}

# Cria diretório de backup
if (!(Test-Path $BackupDirectory)) {
    New-Item `
        -ItemType Directory `
        -Path $BackupDirectory `
        | Out-Null
}

Write-Host "Iniciando backup..."
Write-Host "Arquivo: $BackupFile"

& $Gbak `
    -b `
    -v `
    -user $User `
    -password $Password `
    $Database `
    $BackupFile

if ($LASTEXITCODE -ne 0) {
    Write-Host "ERRO: Falha ao executar o backup."
    exit 1
}

# Validação do arquivo
if (!(Test-Path $BackupFile)) {
    Write-Host "ERRO: Arquivo de backup não foi criado."
    exit 1
}

$BackupSize = (Get-Item $BackupFile).Length

if ($BackupSize -le 0) {
    Write-Host "ERRO: Arquivo de backup está vazio."
    exit 1
}

Write-Host ""
Write-Host "BACKUP CONCLUÍDO COM SUCESSO"
Write-Host "Arquivo: $BackupFile"
Write-Host "Tamanho: $BackupSize bytes"
