import asyncio
import websockets
import time
import json
import base64
import statistics
import psutil
from cryptography.hazmat.primitives.ciphers.aead import AESGCM, ChaCha20Poly1305
import os

HOST = "192.168.2.182"  # IP du Raspberry Pi
PORT = 8765
MESSAGE_COUNT = 10000
ALGO = "CHACHA"  # "AES" ou "CHACHA"

KEY_AES = b'0123456789abcdef'  # 16 bytes
KEY_CHACHA = b'0123456789abcdef0123456789abcdef'  # 32 bytes
NONCE_SIZE = 12

cpu_usage = []
ram_usage = []
data_sent = 0
latencies = []

def get_system_usage():
    return psutil.cpu_percent(), psutil.virtual_memory().percent

def encrypt_message(plaintext: str):
    nonce = os.urandom(NONCE_SIZE)
    data = plaintext.encode()
    if ALGO == "AES":
        cipher = AESGCM(KEY_AES).encrypt(nonce, data, None)
    else:
        cipher = ChaCha20Poly1305(KEY_CHACHA).encrypt(nonce, data, None)
    return {
        "algo": ALGO,
        "nonce": base64.b64encode(nonce).decode(),
        "cipher": base64.b64encode(cipher).decode()
    }

async def websocket_client():
    global data_sent
    uri = f"ws://{HOST}:{PORT}"
    try:
        async with websockets.connect(uri) as websocket:
            print(f"[Client] Connecté à {uri} - Mode : {ALGO}")
            start = time.time()

            for i in range(MESSAGE_COUNT):
                cpu, ram = get_system_usage()
                cpu_usage.append(cpu)
                ram_usage.append(ram)
                payload = f"msg-{i}|{time.time()}"
                enc = encrypt_message(payload)

                t1 = time.time()
                await websocket.send(json.dumps(enc))
                await websocket.recv()
                t2 = time.time()

                latencies.append(t2 - t1)
                data_sent += len(payload.encode())

            end = time.time()

    except Exception as e:
        print(f"[Client] Erreur : {e}")
        return

    print("\n--- Résumé Benchmark ---")
    print(f"Mode : {ALGO}")
    print(f"Messages envoyés : {MESSAGE_COUNT}")
    print(f"Durée : {end - start:.2f} s")
    print(f"Débit : {data_sent / (end - start) / 1024:.2f} Ko/s")
    print(f"Latence moyenne : {statistics.mean(latencies) * 1000:.2f} ms")
    print(f"CPU moyen : {statistics.mean(cpu_usage):.2f}%")
    print(f"RAM moyenne : {statistics.mean(ram_usage):.2f}%")

if __name__ == "__main__":
    asyncio.run(websocket_client())
