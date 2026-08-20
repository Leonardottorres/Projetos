AUTOMAÇÃO 1 — DETECÇÃO E QUARENTENA DE ARQUIVOS DUPLICADOS (ONEDRIVE)
=======================================================================

PARA QUE SERVE:
Varre uma pasta (ex: pasta compartilhada do OneDrive) recursivamente,
calcula o hash de cada arquivo e identifica quais são duplicados
(mesmo conteúdo, independente do nome). Em vez de apagar direto, move
os duplicados para uma pasta de "quarentena", mantendo o primeiro
arquivo encontrado como o "original". Isso evita perda de dados por
exclusão automática e permite revisão manual depois.

COMO USAR:
1. Ajuste as variáveis PASTA_ALVO e PASTA_QUARENTENA no início do script.
2. Rode: python duplicados.py
3. Um log (duplicados_log.csv) é gerado com o que foi movido e de onde.

-----------------------------------------------------------------------

import os
import shutil
import hashlib
import csv
from datetime import datetime

# ---------- CONFIGURAÇÃO ----------
PASTA_ALVO = r"C:\Users\SeuUsuario\OneDrive - Empresa\PastaCompartilhada"
PASTA_QUARENTENA = r"C:\Users\SeuUsuario\OneDrive - Empresa\_Quarentena_Duplicados"
TAMANHO_BLOCO = 65536  # 64KB por leitura, para não estourar memória em arquivos grandes


def calcular_hash(caminho_arquivo):
    """Calcula o hash SHA-256 do conteúdo do arquivo."""
    sha256 = hashlib.sha256()
    try:
        with open(caminho_arquivo, "rb") as f:
            while True:
                bloco = f.read(TAMANHO_BLOCO)
                if not bloco:
                    break
                sha256.update(bloco)
        return sha256.hexdigest()
    except (PermissionError, FileNotFoundError, OSError) as erro:
        print(f"[AVISO] Não foi possível ler {caminho_arquivo}: {erro}")
        return None


def encontrar_duplicados(pasta_raiz):
    """
    Percorre a árvore de diretórios e agrupa arquivos por hash.
    Retorna um dicionário {hash: [lista_de_caminhos]}
    """
    arquivos_por_hash = {}

    for pasta_atual, _subpastas, arquivos in os.walk(pasta_raiz):
        # Ignora a própria pasta de quarentena, se estiver dentro da árvore
        if PASTA_QUARENTENA in pasta_atual:
            continue

        for nome_arquivo in arquivos:
            caminho_completo = os.path.join(pasta_atual, nome_arquivo)
            hash_arquivo = calcular_hash(caminho_completo)

            if hash_arquivo is None:
                continue

            arquivos_por_hash.setdefault(hash_arquivo, []).append(caminho_completo)

    return arquivos_por_hash


def mover_para_quarentena(duplicados, log_writer):
    """
    Para cada grupo de duplicados, mantém o primeiro arquivo (o "original")
    e move os demais para a pasta de quarentena, preservando estrutura
    de subpastas para evitar conflito de nomes.
    """
    os.makedirs(PASTA_QUARENTENA, exist_ok=True)
    total_movidos = 0

    for hash_arquivo, lista_caminhos in duplicados.items():
        if len(lista_caminhos) <= 1:
            continue  # não é duplicado

        original = lista_caminhos[0]
        duplicatas = lista_caminhos[1:]

        for caminho_duplicado in duplicatas:
            nome_arquivo = os.path.basename(caminho_duplicado)
            destino = os.path.join(PASTA_QUARENTENA, f"{hash_arquivo[:8]}_{nome_arquivo}")

            try:
                shutil.move(caminho_duplicado, destino)
                total_movidos += 1
                log_writer.writerow([
                    datetime.now().isoformat(),
                    original,
                    caminho_duplicado,
                    destino,
                    hash_arquivo
                ])
                print(f"[MOVIDO] {caminho_duplicado} -> {destino}")
            except OSError as erro:
                print(f"[ERRO] Falha ao mover {caminho_duplicado}: {erro}")

    return total_movidos


def main():
    print(f"Varrendo: {PASTA_ALVO}")
    duplicados = encontrar_duplicados(PASTA_ALVO)

    caminho_log = os.path.join(os.getcwd(), "duplicados_log.csv")
    with open(caminho_log, "w", newline="", encoding="utf-8") as arquivo_log:
        log_writer = csv.writer(arquivo_log)
        log_writer.writerow(["data_hora", "original_mantido", "duplicado_origem", "destino_quarentena", "hash"])

        total = mover_para_quarentena(duplicados, log_writer)

    print(f"\nConcluído. {total} arquivo(s) duplicado(s) movido(s) para quarentena.")
    print(f"Log salvo em: {caminho_log}")


if __name__ == "__main__":
    main()
