import paho.mqtt.client as mqtt
import time
import psutil
import statistics
import base64
import os
import threading
from cryptography.hazmat.primitives.ciphers.aead import AESGCM, ChaCha20Poly1305

# Config
BROKER = "192.168.2.102"  # IP du PC
TOPIC = "test/mqtt"
MESSAGE_COUNT = 10000
METRICS_FILE = "mqtt_client_metrics.log"
ALGO = "AES"  # ou "CHACHA"
KEY_AES = b'0123456789abcdef'
KEY_CHACHA = b'0123456789abcdef0123456789abcdef'
NONCE_SIZE = 12

# État global
latencies = []
cpu_usage = []
ram_usage = []
data_sent = 0
is_logging_mqtt = False
lock = threading.Lock()

def encrypt_message(plaintext: str):
    nonce = os.urandom(NONCE_SIZE)
    data = plaintext.encode()
    if ALGO == "AES":
        cipher = AESGCM(KEY_AES).encrypt(nonce, data, None)
    else:
        cipher = ChaCha20Poly1305(KEY_CHACHA).encrypt(nonce, data, None)
    return base64.b64encode(nonce + cipher).decode()

def monitor_mqtt_performance():
    with open(METRICS_FILE, "w") as f:
        f.write("Time(s),CPU(%),RAM(%),IsLogging\n")
        start = time.time()
        while True:
            with lock:
                logging_status = is_logging_mqtt
                current_sent = data_sent
            cpu = psutil.cpu_percent()
            ram = psutil.virtual_memory().percent
            elapsed = time.time() - start
            f.write(f"{elapsed:.2f},{cpu},{ram},{logging_status}\n")
            f.flush()
            cpu_usage.append(cpu)
            ram_usage.append(ram)
            if not logging_status and current_sent >= MESSAGE_COUNT:
                break
            time.sleep(0.5)

def on_connect(client, userdata, flags, rc):
    print("[MQTT-CLIENT] Connecté" if rc == 0 else f"[MQTT-CLIENT] Connexion échouée : {rc}")

client = mqtt.Client()
client.on_connect = on_connect
client.connect(BROKER, 1883, 60)
client.loop_start()

# Lancer le monitoring CPU/RAM
threading.Thread(target=monitor_mqtt_performance, daemon=True).start()

print(f"[MQTT-CLIENT] Envoi de {MESSAGE_COUNT} messages chiffrés avec {ALGO}...")
start_time = time.time()

for i in range(MESSAGE_COUNT):
    with lock:
        if i == 0:
            is_logging_mqtt = True
        elif i == MESSAGE_COUNT - 1:
            is_logging_mqtt = False

    msg = f"msg-{i}|{time.time()}"
    encrypted = encrypt_message(msg)
    t1 = time.time()
    client.publish(TOPIC, encrypted)
    t2 = time.time()
    data_sent += len(encrypted.encode())
    latencies.append(t2 - t1)

end_time = time.time()
client.loop_stop()
client.disconnect()

# Résumé
duration = end_time - start_time
print("\n--- Résumé Benchmark MQTT ---")
print(f"Algo : {ALGO}")
print(f"Messages envoyés : {MESSAGE_COUNT}")
print(f"Durée : {duration:.2f} s")
print(f"Débit : {data_sent / duration / 1024:.2f} Ko/s")
print(f"Latence moyenne : {statistics.mean(latencies)*1000:.2f} ms")
print(f"CPU moyen : {statistics.mean(cpu_usage):.2f}%")
print(f"RAM moyenne : {statistics.mean(ram_usage):.2f}%")
