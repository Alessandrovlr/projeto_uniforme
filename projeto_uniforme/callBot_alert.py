alerta_ativo = pessoas_sem_uniforme > 0


mqtt_client.publish(MQTT_TOPIC_ALERTA, "1" if alerta_ativo else "0")

if alerta_ativo:
    agora = time.time()
    if agora - ultimo_alerta > 120:  # 2 minutos
        ultimo_alerta = agora
        threading.Thread(
            target=enviar_alerta_whatsapp,
            args=("⚠ Alerta: Pessoa sem uniforme detectada!",)
        ).start()