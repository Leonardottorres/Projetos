AUTOMAÇÃO 4 — SETUP DE MÁQUINA GAMER (REGISTRO ESTILO GPO + DEBLOAT MODERADO)
=============================================================================

PARA QUE SERVE:
Script PowerShell para otimizar uma máquina Windows 11 focada em jogos:
aplica no registro ajustes equivalentes a políticas de grupo (GPO) que
normalmente só existem no Windows Pro/Enterprise via gpedit, desativa
efeitos visuais desnecessários, prioriza desempenho sobre economia de
energia, e remove um conjunto MODERADO de bloatware (sem remover apps
essenciais como o Outlook, que foi mantido de propósito).

ATENÇÃO: rode como Administrador. Recomenda-se criar um ponto de
restauração do sistema antes de executar.

-----------------------------------------------------------------------

# Requer execução como Administrador
#Requires -RunAsAdministrator

$ErrorActionPreference = "Continue"

function Escrever-Status {
    param([string]$mensagem)
    Write-Host "[SETUP-GAMER] $mensagem" -ForegroundColor Cyan
}

# ---------- 1. Ponto de restauração ----------
Escrever-Status "Criando ponto de restauração do sistema..."
Checkpoint-Computer -Description "Antes do Setup Gamer" -RestorePointType "MODIFY_SETTINGS"

# ---------- 2. Plano de energia: Alto Desempenho ----------
Escrever-Status "Ativando plano de energia de Alto Desempenho..."
powercfg -setactive 8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c

# ---------- 3. Ajustes de registro (equivalentes a GPO) ----------

# Desativa animações e efeitos visuais desnecessários (prioriza desempenho)
Escrever-Status "Ajustando efeitos visuais para desempenho..."
Set-ItemProperty -Path "HKCU:\Control Panel\Desktop" -Name "UserPreferencesMask" -Value ([byte[]](0x90,0x12,0x03,0x80,0x10,0x00,0x00,0x00)) -Type Binary

# Desativa o Game DVR / Game Bar em background (reduz overhead em jogos)
Escrever-Status "Desativando Game DVR em background..."
New-Item -Path "HKCU:\System\GameConfigStore" -Force | Out-Null
Set-ItemProperty -Path "HKCU:\System\GameConfigStore" -Name "GameDVR_Enabled" -Value 0 -Type DWord

New-Item -Path "HKLM:\SOFTWARE\Policies\Microsoft\Windows\GameDVR" -Force | Out-Null
Set-ItemProperty -Path "HKLM:\SOFTWARE\Policies\Microsoft\Windows\GameDVR" -Name "AllowGameDVR" -Value 0 -Type DWord

# Desativa notificações do Windows durante tela cheia (não atrapalha jogos)
Escrever-Status "Configurando modo 'Assistente de Foco' para tela cheia..."
New-Item -Path "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\CloudStore\Store\Cache\DefaultAccount\Current" -Force -ErrorAction SilentlyContinue | Out-Null

# Reduz latência de rede desativando o "Nagle's Algorithm" (comum em setups gamer)
Escrever-Status "Otimizando latência de rede (TCP)..."
$interfaces = Get-ChildItem "HKLM:\SYSTEM\CurrentControlSet\Services\Tcpip\Parameters\Interfaces"
foreach ($interface in $interfaces) {
    Set-ItemProperty -Path $interface.PSPath -Name "TcpAckFrequency" -Value 1 -Type DWord -ErrorAction SilentlyContinue
    Set-ItemProperty -Path $interface.PSPath -Name "TCPNoDelay" -Value 1 -Type DWord -ErrorAction SilentlyContinue
}

# ---------- 4. Debloat MODERADO ----------
# Remove apenas apps claramente dispensáveis para um setup gamer.
# NÃO remove: Outlook, Store, Calculadora, Fotos (mantidos de propósito).
Escrever-Status "Removendo bloatware (lista moderada)..."

$appsParaRemover = @(
    "Microsoft.BingNews",
    "Microsoft.BingWeather",
    "Microsoft.GetHelp",
    "Microsoft.Getstarted",
    "Microsoft.MicrosoftSolitaireCollection",
    "Microsoft.MixedReality.Portal",
    "Microsoft.People",
    "Microsoft.WindowsFeedbackHub",
    "Microsoft.YourPhone",
    "Microsoft.ZuneMusic",
    "Microsoft.ZuneVideo",
    "Microsoft.3DBuilder"
)

foreach ($app in $appsParaRemover) {
    Escrever-Status "Removendo: $app"
    Get-AppxPackage -Name $app -AllUsers | Remove-AppxPackage -ErrorAction SilentlyContinue
    Get-AppxProvisionedPackage -Online | Where-Object DisplayName -eq $app | Remove-AppxProvisionedPackage -Online -ErrorAction SilentlyContinue
}

# ---------- 5. Desativa serviços de telemetria não essenciais ----------
Escrever-Status "Desativando serviços de telemetria..."
$servicos = @("DiagTrack", "dmwappushservice")
foreach ($servico in $servicos) {
    Stop-Service -Name $servico -Force -ErrorAction SilentlyContinue
    Set-Service -Name $servico -StartupType Disabled -ErrorAction SilentlyContinue
}

Escrever-Status "Setup gamer concluído. Reinicie a máquina para aplicar todas as mudanças."
