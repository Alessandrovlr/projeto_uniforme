import requests

API_KEY = "SUA_API_KEY"
PHONE = "SEU_NUMERO"

def enviar_alerta(mensagem):
    mensagem = mensagem.replace(" ", "%20")
    url = (
        f"https://api.callmebot.com/whatsapp.php?"
        f"phone={PHONE}&text={mensagem}&apikey={API_KEY}"
    )

    try:
        r = requests.get(url, timeout=5)
        if r.status_code == 200:
            print("WhatsApp enviado com sucesso!")
        else:
            print("Falha ao enviar WhatsApp:", r.text)
    except Exception as e:
        print("Erro no envio:", e)