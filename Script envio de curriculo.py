import os
import time
import win32com.client as win32


# ============================================================
# CONFIGURAÇÕES
# ============================================================

# =======================================================================================================
# LEMBRANDO QUE ELE FUNCIONA APENAS COM O OUTLOOK CLASSIC, OUTLOOK NEW NÃO ACEITA INTEGRAÇÕES/AUTOMAÇÕES
# =======================================================================================================


#O TXT É LIDO NO SEGUINTE FORMATO "NOME DA EMPRESA;EMAIL DA EMPRESA"
# EMPRESA X;EMAIL@EMPRESA X

CAMINHO_EMPRESAS = r"C:\Users\ltp-2\Downloads\empresas.txt"

CAMINHO_CURRICULO = (
    r"C:\Users\ltp-2\Downloads\curriculo-leonardo-torres-paiola.pdf"
)

ASSUNTO = "Apresentação profissional – Leonardo Torres"

ATRASO_ENTRE_ENVIOS = 8

# MODO TESTE
# True  = cria os e-mails, e é enviado de forma manual, dando um espaço de 5 a 8 segundos de um e-mail para o outro, caso contrario o outlook bloqueia seu e-mail por spam
# False = envia automaticamente (Não utilizar)
MODO_TESTE = True

# CORPO DO E-MAIL
CORPO_TEMPLATE = """Olá, tudo bem?

Estava pesquisando empresas de Tecnologia da Informação e RH em São José do Rio Preto e conheci (NOME DA EMPRESA). Ao conhecer um pouco mais sobre a empresa, achei interessante entrar em contato para apresentar meu perfil profissional.

Tenho experiência com suporte técnico N1/N2, infraestrutura de TI, redes, Active Directory, Microsoft 365 e atendimento de chamados, além de vivência com ferramentas como GLPI, Jira, Zendesk e TomTicket.

Atualmente, estou buscando uma nova oportunidade na área de TI e gostaria de me colocar à disposição para um bate-papo, caso exista alguma oportunidade compatível com meu perfil, mesmo que não haja uma vaga aberta no momento.

Fico à disposição para encaminhar meu currículo e conversar melhor sobre minha experiência.

Atenciosamente,

Leonardo Torres
"""


# ============================================================
# FUNÇÕES
# ============================================================

def conectar_outlook():
    """
    Conecta ao Outlook Classic através do COM.
    """

    try:
        outlook = win32.Dispatch("Outlook.Application")
        namespace = outlook.GetNamespace("MAPI")

        print("[OK] Outlook Classic conectado.")
        return outlook, namespace

    except Exception as erro:
        print("[ERRO] Não foi possível conectar ao Outlook.")
        print(erro)
        return None, None


def ler_empresas(caminho):
    """
    Lê o arquivo empresas.txt.

    Formato:
    Empresa;email@empresa.com
    """

    if not os.path.exists(caminho):
        print(f"[ERRO] Arquivo não encontrado: {caminho}")
        return []

    empresas = []

    with open(caminho, "r", encoding="utf-8-sig") as arquivo:

        for numero_linha, linha in enumerate(arquivo, start=1):

            linha = linha.strip()

            if not linha:
                continue

            partes = linha.split(";")

            if len(partes) < 2:
                print(
                    f"[AVISO] Linha {numero_linha} ignorada "
                    f"(formato inválido): {linha}"
                )
                continue

            empresa = partes[0].strip()
            email = partes[1].strip()

            if not empresa or not email:
                print(
                    f"[AVISO] Linha {numero_linha} ignorada "
                    f"(empresa ou e-mail vazio)."
                )
                continue

            empresas.append({
                "empresa": empresa,
                "email": email
            })

    return empresas


def validar_arquivos():
    """
    Verifica se os arquivos necessários existem.
    """

    if not os.path.exists(CAMINHO_EMPRESAS):
        print(
            f"[ERRO] Arquivo de empresas não encontrado:\n"
            f"{CAMINHO_EMPRESAS}"
        )
        return False

    if not os.path.exists(CAMINHO_CURRICULO):
        print(
            f"[ERRO] Currículo não encontrado:\n"
            f"{CAMINHO_CURRICULO}"
        )
        return False

    return True


def criar_email(outlook, empresa, email):
    """
    Cria um novo e-mail no Outlook Classic.
    """

    mensagem = outlook.CreateItem(0)

    mensagem.To = email

    mensagem.Subject = ASSUNTO

    corpo = CORPO_TEMPLATE.replace(
        "(NOME DA EMPRESA)",
        empresa
    )

    mensagem.Body = corpo

    # Anexa currículo
    mensagem.Attachments.Add(CAMINHO_CURRICULO)

    return mensagem


def enviar_email(mensagem):
    """
    Envia o e-mail através do Outlook.
    """

    mensagem.Send()


# ============================================================
# PROGRAMA PRINCIPAL
# ============================================================

def main():

    print("=" * 65)
    print("AUTOMAÇÃO DE ENVIO DE CURRÍCULOS")
    print("Python + Outlook Classic")
    print("=" * 65)
    print()

    # --------------------------------------------------------
    # Validação
    # --------------------------------------------------------

    if not validar_arquivos():
        return

    # --------------------------------------------------------
    # Ler empresas
    # --------------------------------------------------------

    empresas = ler_empresas(CAMINHO_EMPRESAS)

    if not empresas:
        print("[ERRO] Nenhuma empresa encontrada.")
        return

    print(f"[OK] {len(empresas)} empresas encontradas.")
    print()

    # --------------------------------------------------------
    # Conectar Outlook
    # --------------------------------------------------------

    outlook, namespace = conectar_outlook()

    if outlook is None:
        return

    # --------------------------------------------------------
    # Mostrar modo atual
    # --------------------------------------------------------

    if MODO_TESTE:
        print("⚠️ MODO DE ENVIO ATIVADO")
        print("Os e-mails serão criados, e enviados após a confirmação.")
    else:
        print("🚀 MODO ENVIO ATIVADO")
        print("Os e-mails serão enviados automaticamente.")

    print()

    # --------------------------------------------------------
    # Confirmação
    # --------------------------------------------------------

    if not MODO_TESTE:

        resposta = input(
            "Digite ENVIAR para iniciar os disparos: "
        ).strip()

        if resposta.upper() != "ENVIAR":
            print("Operação cancelada.")
            return

    # --------------------------------------------------------
    # Processar empresas
    # --------------------------------------------------------

    enviados = 0
    erros = 0

    for indice, dados in enumerate(empresas, start=1):

        empresa = dados["empresa"]
        email = dados["email"]

        print(
            f"[{indice}/{len(empresas)}] "
            f"{empresa} -> {email}"
        )

        try:

            mensagem = criar_email(
                outlook,
                empresa,
                email
            )

            if MODO_TESTE:

                # Exibe o e-mail para conferência
                mensagem.Display()

                print(
                    "   E-mail criado e exibido."
                )

                # Não continua automaticamente enquanto
                # a janela estiver aberta.
                input(
                    "   Pressione ENTER para continuar..."
                )

                try:
                    mensagem.Close(0)
                except:
                    pass

            else:

                enviar_email(mensagem)

                enviados += 1

                print(
                    "   [OK] E-mail enviado."
                )

                # Aguarda antes do próximo
                if indice < len(empresas):

                    print(
                        f"   Aguardando "
                        f"{ATRASO_ENTRE_ENVIOS} segundos..."
                    )

                    time.sleep(ATRASO_ENTRE_ENVIOS)

        except Exception as erro:

            erros += 1

            print(
                f"   [ERRO] Falha ao processar "
                f"{empresa}"
            )

            print(
                f"   Detalhes: {erro}"
            )

    # --------------------------------------------------------
    # Resultado
    # --------------------------------------------------------

    print()
    print("=" * 65)
    print("PROCESSO CONCLUÍDO")
    print("=" * 65)

    if MODO_TESTE:

        print(
            f"E-mails testados: {len(empresas)}"
        )

    else:

        print(
            f"E-mails enviados: {enviados}"
        )

        print(
            f"Erros: {erros}"
        )

    print("=" * 65)


# ============================================================
# EXECUÇÃO
# ============================================================

if __name__ == "__main__":
    main()
