import time
import statistics
import psutil
import base64
import os
import requests
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

# AES settings
KEY_AES = b'0123456789abcdef'
NONCE_SIZE = 12
SERVER_URL = "http://192.168.2.182:8000/test"
NUM_REQUESTS = 10000

def encrypt_message(plaintext: str) -> str:
    aesgcm = AESGCM(KEY_AES)
    nonce = os.urandom(NONCE_SIZE)
    ciphertext = aesgcm.encrypt(nonce, plaintext.encode(), None)
    return base64.b64encode(nonce + ciphertext).decode()

def decrypt_message(encoded_payload: str) -> str:
    raw = base64.b64decode(encoded_payload)
    nonce = raw[:NONCE_SIZE]
    ciphertext = raw[NONCE_SIZE:]
    aesgcm = AESGCM(KEY_AES)
    return aesgcm.decrypt(nonce, ciphertext, None).decode()

def benchmark_client():
    latencies = []
    start_time = time.time()
    cpu_start = psutil.cpu_percent(interval=None)
    mem_start = psutil.virtual_memory().used

    for i in range(NUM_REQUESTS):
        req_start = time.time()
        try:
            payload = encrypt_message("Ping REST AES")
            response = requests.post(SERVER_URL, json={"message": payload})
            req_end = time.time()

            encrypted_response = response.json().get("message", "")
            decrypted = decrypt_message(encrypted_response)
            print(f"Réponse {i+1}/{NUM_REQUESTS}: {decrypted} (Latence: {req_end - req_start:.6f} sec)")

            latencies.append(req_end - req_start)

        except Exception as e:
            print(f"Erreur lors de la requête {i+1}: {e}")

    total_time = time.time() - start_time
    cpu_end = psutil.cpu_percent(interval=None)
    mem_end = psutil.virtual_memory().used

    print("\n--- Résumé Benchmark ---")
    print(f"Total temps d'exécution : {total_time:.6f} sec")
    print(f"Latence moyenne : {statistics.mean(latencies):.6f} sec")
    print(f"Latence max : {max(latencies):.6f} sec")
    print(f"Latence min : {min(latencies):.6f} sec")
    print(f"Utilisation CPU : {cpu_end - cpu_start:.2f}%")
    print(f"Utilisation RAM : {(mem_end - mem_start) / 1024:.2f} KB")

benchmark_client()
