import paho.mqtt.client as mqtt
import time, psutil, statistics, base64, os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM, ChaCha20Poly1305

BROKER = "192.168.2.182"  # IP du Raspberry Pi
PORT = 1883
TOPIC = "test/mqtt"
MESSAGE_COUNT = 10000
ALGO = "CHACHAs"  # ou "CHACHA"

KEY_AES = b'0123456789abcdef'  # 16 bytes
KEY_CHACHA = b'0123456789abcdef0123456789abcdef'  # 32 bytes
NONCE_SIZE = 12

latency_times, cpu_usage, ram_usage = [], [], []

def get_system_usage():
    return psutil.cpu_percent(), psutil.virtual_memory().percent

def encrypt_message(plaintext: str):
    nonce = os.urandom(NONCE_SIZE)
    data = plaintext.encode()
    if ALGO == "AES":
        cipher = AESGCM(KEY_AES).encrypt(nonce, data, None)
    else:
        cipher = ChaCha20Poly1305(KEY_CHACHA).encrypt(nonce, data, None)
    return base64.b64encode(nonce + cipher).decode()

def decrypt_message(payload: str):
    raw = base64.b64decode(payload.encode())
    nonce, cipher = raw[:NONCE_SIZE], raw[NONCE_SIZE:]
    if ALGO == "AES":
        return AESGCM(KEY_AES).decrypt(nonce, cipher, None).decode()
    else:
        return ChaCha20Poly1305(KEY_CHACHA).decrypt(nonce, cipher, None).decode()

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("[MQTT-CLIENT] Connecté au broker")
        client.subscribe(TOPIC)
    else:
        print(f"[MQTT-CLIENT] Connexion échouée : {rc}")

def on_message(client, userdata, msg):
    receive_time = time.time()
    try:
        decrypted = decrypt_message(msg.payload.decode())
        send_time = float(decrypted.split("|")[1])
        latency_times.append(receive_time - send_time)
    except Exception as e:
        print(f"[MQTT-CLIENT] Erreur : {e}")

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
    payload = f"msg-{i}|{time.time()}"
    encrypted = encrypt_message(payload)
    client.publish(TOPIC, encrypted)
    print(f"[MQTT-CLIENT] Message {i} chiffré envoyé")

client.loop_stop()
client.disconnect()

if latency_times:
    print("\n--- Résumé Benchmark ---")
    print(f"Mode chiffrement : {ALGO}")
    print(f"Latence moyenne : {statistics.mean(latency_times) * 1000:.2f} ms")
    print(f"Latence max : {max(latency_times) * 1000:.2f} ms")
    print(f"Latence min : {min(latency_times) * 1000:.2f} ms")
    print(f"CPU moyen : {statistics.mean(cpu_usage):.2f}%")
    print(f"RAM moyenne : {statistics.mean(ram_usage):.2f}%")
else:
    print("[MQTT-CLIENT] Aucun message reçu.")
