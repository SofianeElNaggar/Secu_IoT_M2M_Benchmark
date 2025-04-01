# mqtt_client.py (PC)
import paho.mqtt.client as mqtt
import time
import psutil
import statistics

BROKER = "192.168.2.182"  # IP du Raspberry Pi
PORT = 1883
TOPIC = "test/mqtt"
MESSAGE_COUNT = 10000

latency_times = []
cpu_usage = []
ram_usage = []

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("[MQTT-CLIENT] Connecté au broker")
        client.subscribe(TOPIC)
    else:
        print(f"[MQTT-CLIENT] Connexion échouée : {rc}")

def on_message(client, userdata, msg):
    global latency_times
    receive_time = time.time()
    try:
        send_time = float(msg.payload.decode().split("|")[1])
        latency_times.append(receive_time - send_time)
    except ValueError:
        print("[MQTT-CLIENT] Erreur lors du parsing")

def get_system_usage():
    return psutil.cpu_percent(), psutil.virtual_memory().percent

client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message
client.connect(BROKER, PORT, 60)
client.loop_start()

print(f"[MQTT-CLIENT] Envoi de {MESSAGE_COUNT} messages...")
for i in range(MESSAGE_COUNT):
    cpu, ram = get_system_usage()
    cpu_usage.append(cpu)
    ram_usage.append(ram)
    timestamp = time.time()
    message = f"Test message {i}|{timestamp}"
    client.publish(TOPIC, message)
    print(f"[MQTT-CLIENT] Message envoyé : {message}")

client.loop_stop()
client.disconnect()

if latency_times:
    print("\n--- Résumé Benchmark ---")
    print(f"Latence moyenne : {statistics.mean(latency_times):.6f} sec")
    print(f"Latence max : {max(latency_times):.6f} sec")
    print(f"Latence min : {min(latency_times):.6f} sec")
    print(f"CPU moyen : {statistics.mean(cpu_usage):.2f}%")
    print(f"RAM moyenne : {statistics.mean(ram_usage):.2f}%")
else:
    print("[MQTT-CLIENT] Aucun message reçu, test échoué.")
