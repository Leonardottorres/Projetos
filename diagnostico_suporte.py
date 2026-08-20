import platform
import socket
import psutil
import datetime

def get_size(bytes, suffix="B"):
    """Converte bytes para um formato legível (KB, MB, GB, etc.)"""
    factor = 1024
    for unit in ["", "K", "M", "G", "T", "P"]:
        if bytes < factor:
            return f"{bytes:.2f}{unit}{suffix}"
        bytes /= factor

def generate_support_report():
    print("="*40, "Relatório de Suporte de TI", "="*40)
    print(f"Data e Hora do Diagnóstico: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("\n--- Informações do Sistema ---")
    
    # Informações do SO e Máquina
    uname = platform.uname()
    print(f"Sistema: {uname.system}")
    print(f"Nome do Computador: {uname.node}")
    print(f"Versão do SO: {uname.release} ({uname.version})")
    print(f"Arquitetura: {uname.machine}")

    print("\n--- Informações de Rede ---")
    # Captura o IP local
    hostname = socket.gethostname()
    try:
        ip_address = socket.gethostbyname(hostname)
        print(f"Hostname: {hostname}")
        print(f"Endereço IP (IPv4): {ip_address}")
    except Exception as e:
        print(f"Não foi possível obter o IP: {e}")

    print("\n--- Desempenho do Processador (CPU) ---")
    print(f"Núcleos Físicos: {psutil.cpu_count(logical=False)}")
    print(f"Total de Núcleos: {psutil.cpu_count(logical=True)}")
    print(f"Uso atual da CPU: {psutil.cpu_percent(interval=1)}%")

    print("\n--- Memória RAM ---")
    svmem = psutil.virtual_memory()
    print(f"Total: {get_size(svmem.total)}")
    print(f"Disponível: {get_size(svmem.available)}")
    print(f"Em uso: {get_size(svmem.used)}")
    print(f"Porcentagem de Uso: {svmem.percent}%")

    print("\n--- Armazenamento (Disco C:) ---")
    # Para Windows mude para 'C:\\', para Linux/Mac mude para '/'
    try:
        partitions = psutil.disk_partitions()
        for partition in partitions:
            if partition.mountpoint in ['C:\\', '/']:
                partition_usage = psutil.disk_usage(partition.mountpoint)
                print(f"Disco: {partition.device}")
                print(f"Total: {get_size(partition_usage.total)}")
                print(f"Livre: {get_size(partition_usage.free)}")
                print(f"Em uso: {get_size(partition_usage.used)} ({partition_usage.percent}%)")
    except Exception as e:
        print("Erro ao ler o disco.")

    print("="*108)
    print("Por favor, copie as informações acima e envie para a sua equipe de suporte.")

if __name__ == "__main__":
    generate_support_report()
    input("\nPressione ENTER para sair...")
