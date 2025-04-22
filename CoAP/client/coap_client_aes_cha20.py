import asyncio
import time
import statistics
import psutil
import base64
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from aiocoap import *

NUM_REQUESTS = 10000
SERVER_URI = "coap://192.168.2.182/test"

# AES parameters
KEY_AES = b'0123456789abcdef'  # 16 bytes
NONCE_SIZE = 12


def generate_nonce() -> bytes:
    nonce = os.urandom(NONCE_SIZE + 5)  # on en génère un peu plus pour être sûr
    return nonce[:NONCE_SIZE]  # on force à 12 octets pile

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

async def benchmark_client():
    protocol = await Context.create_client_context()
    latencies = []
    start_time = time.time()
    cpu_start = psutil.cpu_percent(interval=None)
    mem_start = psutil.virtual_memory().used

    for i in range(NUM_REQUESTS):
        req_start = time.time()
        message = f"msg-{i}|{time.time()}"
        encrypted_payload = encrypt_message(message)

        request = Message(code=GET, uri=SERVER_URI, payload=encrypted_payload.encode())

        try:
            response = await protocol.request(request).response
            req_end = time.time()
            latencies.append(req_end - req_start)

            decrypted_response = decrypt_message(response.payload)
            print(f"Réponse {i+1}/{NUM_REQUESTS}: {decrypted_response} (Latence: {latencies[-1]:.6f} sec)")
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

asyncio.run(benchmark_client())
