import time
import statistics
import psutil
import base64
import os
import requests
import threading
from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305

# ChaCha20 config
KEY_CHACHA = b'0123456789abcdef0123456789abcdef'  # 32 bytes
NONCE_SIZE = 12
SERVER_URL = "http://192.168.2.182:8001/test"
NUM_REQUESTS = 10000
METRICS_FILE = "rest_client_chacha_metrics.log"

latencies = []
cpu_usage = []
ram_usage = []
data_received = 0
is_logging_rest = False
lock = threading.Lock()

def encrypt_message(plaintext: str) -> str:
    nonce = os.urandom(NONCE_SIZE)
    cipher = ChaCha20Poly1305(KEY_CHACHA)
    ciphertext = cipher.encrypt(nonce, plaintext.encode(), None)
    return base64.b64encode(nonce + ciphertext).decode()

def decrypt_message(encoded_payload: str) -> str:
    raw = base64.b64decode(encoded_payload)
    nonce = raw[:NONCE_SIZE]
    ciphertext = raw[NONCE_SIZE:]
    cipher = ChaCha20Poly1305(KEY_CHACHA)
    return cipher.decrypt(nonce, ciphertext, None).decode()

def monitor_rest_performance():
    with open(METRICS_FILE, "w") as f:
        f.write("Time(s),CPU(%),RAM(%),IsLogging\n")
        start = time.time()
        while True:
            with lock:
                logging_status = is_logging_rest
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

def benchmark_client():
    global data_received, is_logging_rest
    print(f"[Client] Connexion à {SERVER_URL}")
    threading.Thread(target=monitor_rest_performance, daemon=True).start()
    start_time = time.time()

    for i in range(NUM_REQUESTS):
        with lock:
            if i == 0:
                is_logging_rest = True
            elif i == NUM_REQUESTS - 1:
                is_logging_rest = False

        req_start = time.time()
        try:
            payload = encrypt_message("Ping REST ChaCha20")
            response = requests.post(SERVER_URL, json={"message": payload})
            req_end = time.time()

            encrypted_response = response.json().get("message", "")
            decrypted = decrypt_message(encrypted_response)
            print(f"Réponse {i+1}/{NUM_REQUESTS}: {decrypted} (Latence: {req_end - req_start:.6f} sec)")

            latencies.append(req_end - req_start)
            data_received += len(encrypted_response.encode())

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

benchmark_client()
