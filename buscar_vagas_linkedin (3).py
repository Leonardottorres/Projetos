"""
buscar_vagas_linkedin.py

Lê os posts do LinkedIn (feed de "conteúdo"/posts) para vários cargos
(analista de suporte, suporte técnico, analista de infraestrutura etc. —
veja CARGOS_ALVO), filtra apenas os que parecem ser vagas REMOTAS e salva
os resultados em um CSV, para você usar depois na hora de enviar o currículo.

COMO FUNCIONA
--------------
O LinkedIn exige login e bloqueia bots agressivamente (não dá pra usar
requests + BeautifulSoup direto). Por isso o script abre um Chrome de verdade
via Selenium, você faz login manualmente (ou já fica logado se usar seu
profile do Chrome), e o script rola a página e lê os posts que aparecem.

IMPORTANTE — LEIA ANTES DE USAR
--------------------------------
- Automação/scraping no LinkedIn viola os Termos de Uso deles. Use com
  moderação (poucas execuções por dia, sem rodar 24/7), de preferência com
  sua própria conta e para uso pessoal. Excesso de automação pode levar a
  restrição/bloqueio da conta.
- O LinkedIn muda o HTML do site com frequência. Se o script parar de achar
  posts, provavelmente os seletores (CSS/XPath) precisam ser atualizados.
- Isso NÃO é a API oficial do LinkedIn — é leitura da página renderizada.

REQUISITOS
----------
pip install selenium webdriver-manager

Você também precisa ter o Google Chrome instalado na máquina.

COMO USAR
---------
1. Ajuste as constantes na seção CONFIG abaixo se quiser.
2. Rode: python buscar_vagas_linkedin.py
3. Uma janela do Chrome vai abrir. Faça login no LinkedIn manualmente
   (você tem LOGIN_WAIT_SECONDS segundos, hoje configurado em 30s).
4. O script fica RODANDO SEM FECHAR o navegador: refaz a busca a cada
   LOOP_INTERVAL_MINUTES minutos (hoje 15min), salvando as vagas novas em
   vagas_remotas.csv (sem duplicar) e ignorando as que já apareceram antes.
5. Para parar, use Ctrl+C no terminal — só aí o navegador é fechado.
"""

import csv
import os
import re
import time
import unicodedata
import urllib.parse
from datetime import datetime

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

# ============================== CONFIG ==============================

# Cargos que você quer. O script faz UMA busca no LinkedIn para cada item
# desta lista (acrescentando "vaga" na busca) e aceita o post se o texto
# contiver qualquer um desses termos (comparação sem acento/maiúscula).
CARGOS_ALVO = [
    "analista de suporte",
    "analista de suporte tecnico",
    "suporte tecnico",
    "assistente de suporte",
    "analista de infraestrutura",
    "assistente de infraestrutura",
]

# Pausa entre uma busca e outra dentro da mesma rodada (evita bater muitas
# buscas seguidas muito rápido)
PAUSA_ENTRE_BUSCAS_SEGUNDOS = 8

OUTPUT_CSV = "vagas_remotas.csv"

# Tempo (segundos) que você tem para fazer login manualmente na janela do Chrome
LOGIN_WAIT_SECONDS = 30

# Quantas vezes o script vai rolar a página para carregar mais posts, a cada rodada de busca
SCROLL_ROUNDS = 15
SCROLL_PAUSE_SECONDS = 2.5

# De quanto em quanto tempo (minutos) o script refaz a busca, sem fechar o navegador
LOOP_INTERVAL_MINUTES = 15

# Palavras que indicam vaga REMOTA (case-insensitive)
REMOTE_KEYWORDS = [
    "remoto",
    "100% remoto",
    "totalmente remoto",
    "home office",
    "trabalho remoto",
    "remote",
    "trabalho de casa",
]

# Palavras que, se presentes, DESQUALIFICAM a vaga (ex.: presencial/híbrido)
EXCLUDE_KEYWORDS = [
    "presencial",
    "híbrido",
    "hibrido",
]

# =====================================================================


def normalizar(texto: str) -> str:
    """Minúsculas e sem acento, pra comparar 'técnico' com 'tecnico' etc."""
    texto = texto.lower()
    texto = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in texto if not unicodedata.combining(c))


CARGOS_ALVO_NORM = [normalizar(c) for c in CARGOS_ALVO]


def cargo_bate(texto: str) -> bool:
    texto_norm = normalizar(texto)
    return any(cargo in texto_norm for cargo in CARGOS_ALVO_NORM)


def montar_urls_busca() -> list:
    """Gera uma URL de busca de posts por cargo, ordenada por data."""
    base = (
        "https://www.linkedin.com/search/results/content/"
        "?keywords={q}&origin=GLOBAL_SEARCH_HEADER&sortBy=%5B%22date_posted%22%5D"
    )
    urls = []
    for cargo in CARGOS_ALVO:
        q = urllib.parse.quote(f"{cargo} vaga")
        urls.append(base.format(q=q))
    return urls


def montar_driver() -> webdriver.Chrome:
    """Abre um Chrome visível (não headless) para reduzir bloqueio por bot."""
    options = Options()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-notifications")
    # Se quiser reaproveitar seu login do Chrome (evita logar toda vez),
    # descomente as duas linhas abaixo e ajuste o caminho do seu profile:
    # options.add_argument(r"--user-data-dir=C:\Users\SEU_USUARIO\AppData\Local\Google\Chrome\User Data")
    # options.add_argument("--profile-directory=Default")
    return webdriver.Chrome(options=options)


def carregar_urls_ja_salvas(caminho_csv: str) -> set:
    """Evita duplicar vagas já salvas em execuções anteriores."""
    if not os.path.exists(caminho_csv):
        return set()
    urls = set()
    with open(caminho_csv, newline="", encoding="utf-8") as f:
        for linha in csv.DictReader(f):
            urls.add(linha.get("link", ""))
    return urls


def eh_vaga_remota(texto: str) -> bool:
    texto_norm = normalizar(texto)
    tem_remoto = any(normalizar(p) in texto_norm for p in REMOTE_KEYWORDS)
    tem_exclusao = any(normalizar(p) in texto_norm for p in EXCLUDE_KEYWORDS)
    return tem_remoto and not tem_exclusao


def extrair_link_post(post_element) -> str:
    """Tenta achar um link permanente do post (nem sempre existe)."""
    try:
        link_el = post_element.find_element(
            By.CSS_SELECTOR, "a.app-aware-link[href*='/feed/update/']"
        )
        return link_el.get_attribute("href").split("?")[0]
    except Exception:
        return ""


def extrair_autor(post_element) -> str:
    try:
        autor_el = post_element.find_element(
            By.CSS_SELECTOR, ".update-components-actor__title span[aria-hidden='true']"
        )
        return autor_el.text.strip()
    except Exception:
        return "N/A"


def coletar_posts(driver) -> list:
    """Rola a página e coleta o texto visível de cada post carregado."""
    for i in range(SCROLL_ROUNDS):
        driver.find_element(By.TAG_NAME, "body").send_keys(Keys.END)
        time.sleep(SCROLL_PAUSE_SECONDS)

    # Seletor dos containers de post no feed de resultados de busca.
    # Se o LinkedIn mudar o HTML, este seletor precisa ser atualizado.
    posts = driver.find_elements(
        By.CSS_SELECTOR, "div.feed-shared-update-v2, li.reusable-search__result-container"
    )
    return posts


def salvar_vagas(novas_vagas: list) -> None:
    if not novas_vagas:
        return
    arquivo_existe = os.path.exists(OUTPUT_CSV)
    with open(OUTPUT_CSV, "a", newline="", encoding="utf-8") as f:
        campos = ["data_coleta", "autor", "link", "texto", "curriculo_enviado"]
        writer = csv.DictWriter(f, fieldnames=campos)
        if not arquivo_existe:
            writer.writeheader()
        writer.writerows(novas_vagas)
    print(f"{len(novas_vagas)} vaga(s) remota(s) nova(s) salva(s) em {OUTPUT_CSV}")


def rodar_uma_busca(driver, search_url: str, ja_salvas: set) -> None:
    driver.get(search_url)
    time.sleep(4)

    posts = coletar_posts(driver)
    print(f"{len(posts)} posts carregados na página. Filtrando vagas remotas...")

    novas_vagas = []
    for post in posts:
        texto = post.text.strip()
        if not texto:
            continue
        if not cargo_bate(texto):
            continue
        if not eh_vaga_remota(texto):
            continue

        link = extrair_link_post(post)
        if link and link in ja_salvas:
            continue  # já salva em execução anterior

        autor = extrair_autor(post)
        snippet = re.sub(r"\s+", " ", texto)[:500]

        novas_vagas.append(
            {
                "data_coleta": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "autor": autor,
                "link": link,
                "texto": snippet,
                "curriculo_enviado": "não",
            }
        )
        if link:
            ja_salvas.add(link)

    salvar_vagas(novas_vagas)
    if not novas_vagas:
        print("Nenhuma vaga remota nova encontrada nesta rodada.")


def main():
    ja_salvas = carregar_urls_ja_salvas(OUTPUT_CSV)

    driver = montar_driver()
    try:
        driver.get("https://www.linkedin.com/login")
        print(f"Faça login no LinkedIn na janela do Chrome. Aguardando {LOGIN_WAIT_SECONDS}s...")
        time.sleep(LOGIN_WAIT_SECONDS)

        print(
            "Login concluído (ou tempo esgotado). O script vai ficar rodando, "
            f"refazendo a busca a cada {LOOP_INTERVAL_MINUTES} minuto(s). "
            "Pressione Ctrl+C para parar e fechar o navegador."
        )

        urls_busca = montar_urls_busca()

        while True:
            for i, url in enumerate(urls_busca, start=1):
                print(f"\n[{i}/{len(urls_busca)}] Buscando: {CARGOS_ALVO[i - 1]}")
                try:
                    rodar_uma_busca(driver, url, ja_salvas)
                except Exception as erro:
                    # Não derruba o loop por causa de um erro pontual (ex.: elemento
                    # não encontrado por mudança no HTML do LinkedIn, timeout, etc.)
                    print(f"Erro nesta busca, seguindo para a próxima: {erro}")
                time.sleep(PAUSA_ENTRE_BUSCAS_SEGUNDOS)

            print(f"\nRodada completa. Aguardando {LOOP_INTERVAL_MINUTES} minuto(s) até a próxima...")
            time.sleep(LOOP_INTERVAL_MINUTES * 60)

    except KeyboardInterrupt:
        print("\nParado manualmente (Ctrl+C). Fechando o navegador...")
    finally:
        driver.quit()


if __name__ == "__main__":
    main()
