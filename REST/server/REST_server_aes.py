import time
import threading
import psutil
import base64
import os
from fastapi import FastAPI, Request
from pydantic import BaseModel
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
import uvicorn

# AES settings
KEY_AES = b'0123456789abcdef'
NONCE_SIZE = 12

app = FastAPI()

# Logging
N_LOG_REQUETE = 10000
request_count = 0
is_logging = False
lock = threading.Lock()

def decrypt_message(encoded_payload: str) -> str:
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

class Payload(BaseModel):
    message: str

@app.post("/test")
async def test_endpoint(data: Payload):
    global request_count, is_logging

    with lock:
        request_count += 1
        if request_count == 1:
            is_logging = True
        elif request_count >= N_LOG_REQUETE:
            is_logging = False

    try:
        decrypted = decrypt_message(data.message)
        print(f"[REST] Message reçu (déchiffré): {decrypted}")
    except Exception as e:
        print(f"[Erreur] Échec déchiffrement: {e}")
        return {"message": encrypt_message("Erreur de déchiffrement")}

    response_payload = encrypt_message("Hello from API REST (AES)!")
    return {"message": response_payload}

def monitor_performance():
    with open("server_metrics_rest.log", "w") as log_file:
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

if __name__ == "__main__":
    threading.Thread(target=monitor_performance, daemon=True).start()
    uvicorn.run(app, host="0.0.0.0", port=8000)
