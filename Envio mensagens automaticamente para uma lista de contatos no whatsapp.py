AUTOMAÇÃO 3 — ENVIO AUTOMATIZADO DE MENSAGENS NO WHATSAPP
=============================================================================

PARA QUE SERVE:
Envia mensagens automaticamente para uma lista de contatos no WhatsApp.
Duas versões: uma via JavaScript rodando no console do navegador
(WhatsApp Web), outra via Python simulando digitação/clipboard no
app desktop do WhatsApp. Útil para avisos em massa, lembretes, etc.
Envolve lidar com timing assíncrono (esperar a página/contato carregar
antes de enviar).

ATENÇÃO: envio em massa automatizado pode violar os Termos de Uso do
WhatsApp e resultar em bloqueio do número. Use com moderação e
preferencialmente para poucos contatos/uso pessoal.

-----------------------------------------------------------------------
VERSÃO 1 — Python (clipboard + automação de teclado, app desktop)
-----------------------------------------------------------------------
Como usar:
1. Instale as dependências: pip install pyperclip pyautogui pygetwindow
2. Abra o WhatsApp Desktop e deixe a janela visível.
3. Ajuste a lista de contatos e a mensagem.
4. Rode o script. Ele usa a busca do WhatsApp (Ctrl+F), cola o nome
   do contato, abre a conversa, cola a mensagem (via clipboard, para
   preservar acentos) e pressiona Enter.

import time
import pyperclip
import pyautogui
import pygetwindow as gw

# Lista de nomes de contatos EXATAMENTE como aparecem no WhatsApp
CONTATOS = [
    "João Silva",
    "Maria Souza"
]

MENSAGEM = "Olá! Esta é uma mensagem automática de teste."

# Tempos de espera (ajustar conforme desempenho da máquina)
ESPERA_FOCAR_JANELA = 1
ESPERA_ABRIR_BUSCA = 0.5
ESPERA_CARREGAR_CONVERSA = 1.5
ESPERA_ENTRE_CONTATOS = 2


def focar_janela_whatsapp():
    """Encontra e traz para frente a janela do WhatsApp Desktop."""
    janelas = gw.getWindowsWithTitle("WhatsApp")
    if not janelas:
        raise RuntimeError("Janela do WhatsApp não encontrada. Verifique se o app está aberto.")

    janela = janelas[0]
    janela.activate()
    time.sleep(ESPERA_FOCAR_JANELA)


def abrir_conversa(nome_contato):
    """Usa Ctrl+F (busca) para localizar e abrir a conversa do contato."""
    pyautogui.hotkey("ctrl", "f")
    time.sleep(ESPERA_ABRIR_BUSCA)

    # Copia o nome para o clipboard e cola, para evitar problemas de acentuação
    pyperclip.copy(nome_contato)
    pyautogui.hotkey("ctrl", "v")
    time.sleep(ESPERA_ABRIR_BUSCA)

    # Pressiona Enter/seta para baixo + Enter para abrir o primeiro resultado
    pyautogui.press("down")
    pyautogui.press("enter")
    time.sleep(ESPERA_CARREGAR_CONVERSA)


def enviar_mensagem_atual(texto):
    """Cola a mensagem no campo de texto ativo e envia."""
    pyperclip.copy(texto)
    pyautogui.hotkey("ctrl", "v")
    time.sleep(0.3)
    pyautogui.press("enter")


def main():
    focar_janela_whatsapp()

    for contato in CONTATOS:
        print(f"Enviando para: {contato}")
        try:
            abrir_conversa(contato)
            enviar_mensagem_atual(MENSAGEM)
            print(f"[OK] Mensagem enviada para {contato}")
        except Exception as erro:
            print(f"[ERRO] Falha ao enviar para {contato}: {erro}")

        time.sleep(ESPERA_ENTRE_CONTATOS)

    print("Envio concluído para todos os contatos.")


if __name__ == "__main__":
    main()
