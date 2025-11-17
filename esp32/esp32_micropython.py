import network
from umqtt.simple import MQTTClient
from machine import Pin
import time

SSID = "SEU_WIFI"
PASSWORD = "SENHA_WIFI"

BROKER = "broker.hivemq.com"
TOPIC = b"iot/uniforme/alerta"

led = Pin(2, Pin.OUT)
buzzer = Pin(4, Pin.OUT)

wifi = network.WLAN(network.STA_IF)
wifi.active(True)
wifi.connect(SSID, PASSWORD)

while not wifi.isconnected():
    time.sleep(0.5)

print("WiFi conectado:", wifi.ifconfig())


def sub_cb(topic, msg):
    print("Mensagem recebida:", msg)

    if msg == b"1":
        led.value(True)
        buzzer.value(True)
    else:
        led.value(False)
        buzzer.value(False)



client = MQTTClient("ESP32", BROKER)
client.set_callback(sub_cb)
client.connect()
client.subscribe(TOPIC)

print("Conectado ao MQTT e inscrito no tópico")


while True:
    client.check_msg()
    time.sleep(0.1)
