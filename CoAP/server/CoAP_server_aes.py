import asyncio
import threading
import time
import psutil
import base64
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from aiocoap import resource, Message, Context

# AES configuration
KEY_AES = b'0123456789abcdef'  # 16 bytes
NONCE_SIZE = 12

# Log & monitoring
N_LOG_REQUETE = 10000
request_count = 0
is_logging = False
lock = threading.Lock()

def decrypt_message(encoded_payload: bytes) -> str:
    raw = base64.b64decode(encoded_payload)
    nonce = raw[:NONCE_SIZE]
    ciphertext = raw[NONCE_SIZE:]
    aesgcm = AESGCM(KEY_AES)
    return aesgcm.decrypt(nonce, ciphertext, None).decode()

def encrypt_message(plaintext: str) -> str:
    aesgcm = AESGCM(KEY_AES)
    nonce = os.urandom(NONCE_SIZE)
    ciphertext = aesgcm.encrypt(nonce, plaintext.encode(), None)
    return base64.b64encode(nonce + ciphertext).decode()

class CoAPServer(resource.Resource):
    async def render_get(self, request):
        global request_count, is_logging
        
        with lock:
            request_count += 1
            if request_count == 1:
                is_logging = True
            elif request_count >= N_LOG_REQUETE:
                is_logging = False

        try:
            decrypted = decrypt_message(request.payload)
            print(f"[CoAP] Message reçu (déchiffré): {decrypted}")
        except Exception as e:
            print(f"[Erreur] Échec déchiffrement: {e}")
            return Message("Erreur de déchiffrement")

        response_payload = encrypt_message("Hello from Raspberry Pi!")
        return Message(payload=response_payload.encode())

def monitor_performance():
    with open("server_metrics.log", "w") as log_file:
        log_file.write("Time(s),CPU(%),RAM(%),IsLogging\n")
        while True:
            cpu = psutil.cpu_percent(interval=None)
            ram = psutil.virtual_memory().percent
            with lock:
                logging_status = is_logging
            log_file.write(f"{time.time()},{cpu},{ram},{logging_status}\n")
            log_file.flush()
            if request_count >= N_LOG_REQUETE:
                break
            time.sleep(0.5)

async def main():
    monitoring_thread = threading.Thread(target=monitor_performance, daemon=True)
    monitoring_thread.start()

    root = resource.Site()
    root.add_resource(('.well-known', 'core'), resource.WKCResource(root))
    root.add_resource(('test',), CoAPServer())

    context = await Context.create_server_context(root, bind=('::', 5683))
    print("Serveur CoAP AES démarré sur le port 5683...")

    await asyncio.get_running_loop().create_future()

asyncio.run(main())
