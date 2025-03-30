import paho.mqtt.client as mqtt
import time
import statistics
import psutil

# Configuration du broker MQTT
BROKER = "192.168.2.181"  # Remplace par l'adresse IP du Raspberry Pi
PORT = 1883
TOPIC = "test/mqtt"
CLIENT_ID = "mqtt_benchmark_tester"

# Variables de test
latency_times = []
message_count = 50
cpu_usage = []
ram_usage = []
data_transmitted = 0

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("[MQTT] Connecté au broker")
        client.subscribe(TOPIC)
    else:
        print(f"[MQTT] Échec de connexion avec le code {rc}")

def on_message(client, userdata, msg):
    global data_transmitted
    receive_time = time.time()
    send_time = float(msg.payload.decode().split("|")[1])
    latency = receive_time - send_time
    latency_times.append(latency)
    data_transmitted += len(msg.payload)
    print(f"[MQTT] Message reçu avec une latence de {latency:.6f} sec")

# Création du client MQTT
client = mqtt.Client(client_id=CLIENT_ID)
client.on_connect = on_connect
client.on_message = on_message

# Connexion au broker
print("[MQTT] Connexion en cours...")
client.connect(BROKER, PORT, 60)
client.loop_start()

time.sleep(2)  # Attente de la connexion

# Envoi des messages et mesure de performance
print(f"[MQTT] Test d'envoi de {message_count} messages...")
for i in range(message_count):
    cpu_usage.append(psutil.cpu_percent())
    ram_usage.append(psutil.virtual_memory().percent)
    send_time = time.time()
    message = f"Test message {i}|{send_time}"
    client.publish(TOPIC, message)
    time.sleep(0.5)  # Intervalle entre les messages

# Attente des messages reçus
time.sleep(5)

# Arrêter le client MQTT
client.loop_stop()
client.disconnect()
print("[MQTT] Déconnecté")

# Analyse des performances
if latency_times:
    avg_latency = statistics.mean(latency_times)
    min_latency = min(latency_times)
    max_latency = max(latency_times)
    avg_cpu = statistics.mean(cpu_usage)
    avg_ram = statistics.mean(ram_usage)
    avg_bandwidth = data_transmitted / sum(latency_times) if sum(latency_times) > 0 else 0

    print("\n[MQTT] Résultats des tests de benchmark :")
    print(f"- Nombre de messages envoyés : {message_count}")
    print(f"- Latence moyenne : {avg_latency:.6f} sec")
    print(f"- Latence minimale : {min_latency:.6f} sec")
    print(f"- Latence maximale : {max_latency:.6f} sec")
    print(f"- Débit moyen : {avg_bandwidth:.2f} bytes/sec")
    print(f"- Consommation CPU moyenne : {avg_cpu:.2f}%")
    print(f"- Consommation RAM moyenne : {avg_ram:.2f}%")
else:
    print("\n[MQTT] Aucun message reçu, test échoué.")
