import os
import time
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders

# ============================================================
#    **              CONFIGURAÇÕES              **  
# ============================================================

NOME = "Raphael-Henrique" 
 
# =======================================================================================================
# CONFIGURAÇÕES DE SMTP PARA LINUX E OUTROS SISTEMAS (SUBSTITUI O OUTLOOK CLASSIC)
# =======================================================================================================
# Configure aqui os dados do seu provedor de e-mail.
# Para Outlook/Hotmail: smtp.office365.com (Porta 587)
# Para Gmail: smtp.gmail.com (Porta 587) - Exige "Senha de Aplicativo" na conta do Google.
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
EMAIL_REMETENTE = "" # Substitua pelo seu e-mail de envio
SENHA_REMETENTE = ""  # Substitua pela sua senha de aplicativo ou senha real (não recomendado)

# =======================================================================================================
# CONFIGURAÇÕES DE CAMINHOS
# =======================================================================================================
CAMINHO_EMPRESAS = "empresas.txt"
CAMINHO_CURRICULO = f"curriculo-{NOME}.pdf"


# =======================================================================================================
# CONFIGURAÇÕES DE E-MAIL
# =======================================================================================================
ASSUNTO = f"Apresentação profissional – {NOME}" # Assunto do e-mail
CIDADE = "Maringá" # Cidade onde você está buscando oportunidades de emprego
ATRASO_ENTRE_ENVIOS = 8 # em segundos, para evitar bloqueios de envio em massa (recomendado: 5 a 10 segundos)


# =======================================================================================================
# MODO DE TESTE
# =======================================================================================================
# True  = cria os e-mails e exibe no terminal, dando a opção de continuar (não envia de verdade)
# False = envia automaticamente pelo SMTP
MODO_TESTE = False


# =======================================================================================================
# CONFIGURAÇÃO DO CORPO DO E-MAIL
# =======================================================================================================
# O TXT É LIDO NO SEGUINTE FORMATO "NOME DA EMPRESA;EMAIL DA EMPRESA"
# EMPRESA X;EMAIL@EMPRESA X

# CORPO DO E-MAIL
CORPO_TEMPLATE = f"""Olá, tudo bem?

Estava pesquisando empresas de Tecnologia da Informação e Software em {CIDADE} e conheci vocês. Ao conhecer um pouco mais sobre a empresa, achei interessante entrar em contato para apresentar meu perfil profissional.

Tenho experiência com desenvolvimento web, automações de processos e integrações de APIs. Atualmente sou estágiario em Desenvolvimento de Software na PLD UEM.

Minhas principais tecnologias de domínio são: Java, Python, JavaScript/TypeScript, React, Flask, FastAPI, bancos de dados relacionais (SQL) e versionamento de código com Git, além de ter familiaridade com a integração de agentes de I.A agênticas no fluxo de desenvolvimento.

Atualmente, estou buscando uma nova oportunidade de desenvolvedor júnior e gostaria de me colocar à disposição para um bate-papo, caso exista alguma oportunidade compatível com meu perfil.

Fico à disposição para tirar quaisquer dúvidas e conversar melhor sobre minha experiência.

Atenciosamente,

{NOME.split()[0].capitalize()} {NOME.split()[-1].capitalize()}
"""

# ============================================================
# FUNÇÕES
# ============================================================

def conectar_smtp():
    """
    Conecta ao servidor de e-mail (SMTP).
    """
    if MODO_TESTE:
        return True # Retorna dummy no modo teste para não precisar validar senha

    try:
        servidor = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        servidor.starttls()
        servidor.login(EMAIL_REMETENTE, SENHA_REMETENTE)

        print("[OK] Servidor SMTP conectado com sucesso.")
        return servidor

    except Exception as erro:
        print("[ERRO] Não foi possível conectar ao servidor SMTP. Verifique e-mail, senha, servidor e porta.")
        print(erro)
        return None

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

def criar_mensagem(empresa, email_destino):
    """
    Cria o objeto de e-mail (MIME) para envio via SMTP.
    """
    mensagem = MIMEMultipart()
    mensagem['From'] = EMAIL_REMETENTE
    mensagem['To'] = email_destino
    mensagem['Subject'] = ASSUNTO

    corpo = CORPO_TEMPLATE.replace(
        "(NOME DA EMPRESA)",
        empresa
    ).replace(
        "(NOME DO CANDIDATO)",
        NOME
    )

    mensagem.attach(MIMEText(corpo, 'plain', 'utf-8'))

    # Anexa currículo
    try:
        with open(CAMINHO_CURRICULO, "rb") as anexo:
            part = MIMEBase('application', 'octet-stream')
            part.set_payload(anexo.read())
            encoders.encode_base64(part)
            part.add_header(
                'Content-Disposition',
                f'attachment; filename={os.path.basename(CAMINHO_CURRICULO)}'
            )
            mensagem.attach(part)
    except Exception as e:
        print(f"[ERRO] Falha ao anexar arquivo: {e}")
        return None

    return mensagem

def enviar_email(servidor, mensagem, email_destino):
    """
    Envia o e-mail através do servidor SMTP conectado.
    """
    servidor.sendmail(EMAIL_REMETENTE, email_destino, mensagem.as_string())

# ============================================================
# PROGRAMA PRINCIPAL
# ============================================================

def main():

    print("=" * 65)
    print("AUTOMAÇÃO DE ENVIO DE CURRÍCULOS")
    print("Python + SMTP (Compatível com Linux)")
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
    # Conectar SMTP
    # --------------------------------------------------------

    servidor_smtp = conectar_smtp()

    if servidor_smtp is None:
        return

    # --------------------------------------------------------
    # Mostrar modo atual
    # --------------------------------------------------------

    if MODO_TESTE:
        print("⚠️ MODO DE TESTE ATIVADO")
        print("Os e-mails serão gerados e exibidos na tela para conferência, mas NÃO serão enviados.")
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
            if servidor_smtp is not True:
                servidor_smtp.quit()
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
            f"\n[{indice}/{len(empresas)}] "
            f"{empresa} -> {email}"
        )

        try:
            mensagem = criar_mensagem(empresa, email)
            if not mensagem:
                erros += 1
                continue

            if MODO_TESTE:
                print("-" * 50)
                print(f"De: {mensagem['From']}")
                print(f"Para: {mensagem['To']}")
                print(f"Assunto: {mensagem['Subject']}")
                print(f"Anexo: {os.path.basename(CAMINHO_CURRICULO)}")
                print("Corpo:")
                print(CORPO_TEMPLATE.replace("(NOME DA EMPRESA)", empresa))
                print("-" * 50)
                
                input("   Pressione ENTER para continuar para o próximo (ou Ctrl+C para cancelar)...")
                print("   E-mail simulado.")

            else:
                enviar_email(servidor_smtp, mensagem, email)
                enviados += 1
                print("   [OK] E-mail enviado.")

                # Aguarda antes do próximo
                if indice < len(empresas):
                    print(
                        f"   Aguardando "
                        f"{ATRASO_ENTRE_ENVIOS} segundos..."
                    )
                    time.sleep(ATRASO_ENTRE_ENVIOS)

        except KeyboardInterrupt:
            print("\n[AVISO] Processo interrompido pelo usuário.")
            break
        except Exception as erro:
            erros += 1
            print(f"   [ERRO] Falha ao processar {empresa}")
            print(f"   Detalhes: {erro}")

    # --------------------------------------------------------
    # Finalizar Conexão
    # --------------------------------------------------------
    if not MODO_TESTE and servidor_smtp is not True:
        try:
            servidor_smtp.quit()
        except:
            pass

    # --------------------------------------------------------
    # Resultado
    # --------------------------------------------------------

    print()
    print("=" * 65)
    print("PROCESSO CONCLUÍDO")
    print("=" * 65)

    if MODO_TESTE:
        print(f"E-mails testados: {len(empresas)}")
    else:
        print(f"E-mails enviados: {enviados}")
        print(f"Erros: {erros}")

    print("=" * 65)

# ============================================================
# EXECUÇÃO
# ============================================================

if __name__ == "__main__":
    main()
