import paho.mqtt.client as mqtt
import base64
from cryptography.hazmat.primitives.ciphers.aead import AESGCM, ChaCha20Poly1305

# Configuration
TOPIC = "test/mqtt"
BROKER = "0.0.0.0"
ALGO = "AES"  # ou "CHACHA"
KEY_AES = b'0123456789abcdef'
KEY_CHACHA = b'0123456789abcdef0123456789abcdef'
NONCE_SIZE = 12

def decrypt_message(payload: str):
    raw = base64.b64decode(payload.encode())
    nonce, ciphertext = raw[:NONCE_SIZE], raw[NONCE_SIZE:]
    if ALGO == "AES":
        return AESGCM(KEY_AES).decrypt(nonce, ciphertext, None).decode()
    else:
        return ChaCha20Poly1305(KEY_CHACHA).decrypt(nonce, ciphertext, None).decode()

def on_connect(client, userdata, flags, rc):
    print("[MQTT] Connecté au broker" if rc == 0 else f"[MQTT] Connexion échouée : {rc}")
    client.subscribe(TOPIC)

def on_message(client, userdata, msg):
    try:
        decrypted = decrypt_message(msg.payload.decode())
        print(f"[MQTT] Message reçu (déchiffré) : {decrypted}")
    except Exception as e:
        print(f"[MQTT] Erreur déchiffrement : {e}")

client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message
client.connect(BROKER, 1883, 60)
client.loop_forever()
