import cv2
from ultralytics import YOLO
import numpy as np
import paho.mqtt.client as mqtt
import requests
import threading
import time 

MQTT_BROKER = "broker.hivemq.com"
MQTT_TOPIC_ALERTA = "iot/uniforme/alerta"

WHATSAPP_API_KEY = "SEU_API_KEY"
WHATSAPP_PHONE = "SEU_NUMERO"

model = YOLO("yolov8n.pt") 

pessoas_com_uniforme = 0
pessoas_sem_uniforme = 0

alerta_ativo = False
ultimo_alerta_whatsapp = 0 
COOLDOWN_WHATSAPP = 120 

mqtt_client = mqtt.Client()

def enviar_alerta_whatsapp(msg):
    url = (
        f"https://api.callmebot.com/whatsapp.php?"
        f"phone={WHATSAPP_PHONE}&text={msg}&apikey={WHATSAPP_API_KEY}"
    )
    try:
        requests.get(url, timeout=5)
        print("Alerta WhatsApp enviado.")
    except Exception as e:
        print(f"Falha ao enviar WhatsApp: {e}")
        pass


def classificar_uniforme(frame, box):
    x1, y1, x2, y2 = map(int, box)

    pessoa_roi = frame[y1:y2, x1:x2]

    if pessoa_roi.size == 0:
        return "desconhecido"

    hsv = cv2.cvtColor(pessoa_roi, cv2.COLOR_BGR2HSV)
    h, s, v = np.median(hsv.reshape(-1, 3), axis=0)

    if 90 < h < 130 and s > 40:
        return "com_uniforme"

    return "sem_uniforme"


def detectar():
    global pessoas_com_uniforme, pessoas_sem_uniforme
    global alerta_ativo, ultimo_alerta_whatsapp

    cap = cv2.VideoCapture(0)

    while True:
        ret, frame = cap.read()
        if not ret:
            continue

        results = model(frame, stream=True)

        pessoas_com_uniforme = 0
        pessoas_sem_uniforme = 0

        for r in results:
            for box in r.boxes:
                cls = int(box.cls[0])
                conf = float(box.conf[0])

                if cls == 0 and conf > 0.5:
                    x1, y1, x2, y2 = box.xyxy[0]

                    status = classificar_uniforme(frame, (x1, y1, x2, y2))

                    cor = (0, 255, 0) if status == "com_uniforme" else (0, 0, 255)

                    label = "Uniforme" if status == "com_uniforme" else "Sem uniforme"

                    cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), cor, 2)
                    cv2.putText(frame, label, (int(x1), int(y1)-10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, cor, 2)

                    if status == "com_uniforme":
                        pessoas_com_uniforme += 1
                    else:
                        pessoas_sem_uniforme += 1

        
        agora = time.time()

        if pessoas_sem_uniforme > 0:
            
            if not alerta_ativo:
                print("MUDANÇA DE ESTADO: Alerta ATIVADO.")
                alerta_ativo = True
                
                mqtt_client.publish(MQTT_TOPIC_ALERTA, "1")  
                
                ultimo_alerta_whatsapp = agora
                threading.Thread(target=enviar_alerta_whatsapp,
                                 args=("⚠ Alerta: Pessoa sem uniforme detectada!",)).start()
            
            elif agora - ultimo_alerta_whatsapp > COOLDOWN_WHATSAPP:
                print("COOLDOWN: Enviando lembrete de alerta...")
                ultimo_alerta_whatsapp = agora 
                threading.Thread(target=enviar_alerta_whatsapp,
                                 args=("⚠ LEMBRETE: Pessoa sem uniforme AINDA PRESENTE!",)).start()

        else:
            if alerta_ativo:
                print("MUDANÇA DE ESTADO: Alerta DESATIVADO.")
                alerta_ativo = False
                
                mqtt_client.publish(MQTT_TOPIC_ALERTA, "0")
                
                ultimo_alerta_whatsapp = 0

        ret2, jpeg = cv2.imencode('.jpg', frame)
        yield jpeg.tobytes()



def iniciar_mqtt():
    mqtt_client.connect(MQTT_BROKER, 1883, 60)
    mqtt_client.loop_start()


iniciar_mqtt()