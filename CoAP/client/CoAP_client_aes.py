import asyncio
import time
import statistics
import psutil
import base64
import os
import threading
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from aiocoap import *

# Config
NUM_REQUESTS = 10000
SERVER_URI = "coap://192.168.2.111/test"
METRICS_FILE = "coap_aes_client_metrics.log"

# AES parameters
KEY_AES = b'0123456789abcdef'  # 16 bytes
NONCE_SIZE = 12

# Monitoring
latencies = []
cpu_usage = []
ram_usage = []
data_received = 0
is_logging_coap = False
lock = threading.Lock()

def generate_nonce() -> bytes:
    return os.urandom(NONCE_SIZE)

def encrypt_message(plaintext: str) -> str:
    aesgcm = AESGCM(KEY_AES)
    nonce = generate_nonce()
    ciphertext = aesgcm.encrypt(nonce, plaintext.encode(), None)
    return base64.b64encode(nonce + ciphertext).decode()

def decrypt_message(encoded_payload: bytes) -> str:
    raw = base64.b64decode(encoded_payload)
    nonce = raw[:NONCE_SIZE]
    ciphertext = raw[NONCE_SIZE:]
    aesgcm = AESGCM(KEY_AES)
    return aesgcm.decrypt(nonce, ciphertext, None).decode()

def monitor_coap_performance():
    with open(METRICS_FILE, "w") as f:
        f.write("Time(s),CPU(%),RAM(%),IsLogging\n")
        start = time.time()
        while True:
            with lock:
                logging_status = is_logging_coap
                current_recv = data_received
            cpu = psutil.cpu_percent()
            ram = psutil.virtual_memory().percent
            elapsed = time.time() - start
            f.write(f"{elapsed:.2f},{cpu},{ram},{logging_status}\n")
            f.flush()
            cpu_usage.append(cpu)
            ram_usage.append(ram)
            if not logging_status and current_recv >= NUM_REQUESTS:
                break
            time.sleep(0.5)

async def benchmark_client():
    global data_received, is_logging_coap
    protocol = await Context.create_client_context()
    print(f"[Client] Connexion à {SERVER_URI}")
    threading.Thread(target=monitor_coap_performance, daemon=True).start()
    start_time = time.time()

    for i in range(NUM_REQUESTS):
        with lock:
            if i == 0:
                is_logging_coap = True
            elif i == NUM_REQUESTS - 1:
                is_logging_coap = False

        req_start = time.time()
        message = f"msg-{i}|{time.time()}"
        encrypted_payload = encrypt_message(message)

        request = Message(code=GET, uri=SERVER_URI, payload=encrypted_payload.encode())

        try:
            response = await protocol.request(request).response
            req_end = time.time()
            latency = req_end - req_start
            latencies.append(latency)
            data_received += len(response.payload)

            decrypted_response = decrypt_message(response.payload)
            print(f"Réponse {i+1}/{NUM_REQUESTS}: {decrypted_response} (Latence: {latency:.6f} sec)")
        except Exception as e:
            print(f"Erreur lors de la requête {i+1}: {e}")

    total_time = time.time() - start_time

    print("\n--- Résumé Benchmark ---")
    print(f"Messages envoyés : {NUM_REQUESTS}")
    print(f"Temps total : {total_time:.2f} sec")
    print(f"Débit : {data_received / total_time / 1024:.2f} Ko/s")
    print(f"Latence moyenne : {statistics.mean(latencies)*1000:.2f} ms")
    print(f"CPU moyen : {statistics.mean(cpu_usage):.2f}%")
    print(f"RAM moyenne : {statistics.mean(ram_usage):.2f}%")

asyncio.run(benchmark_client())
