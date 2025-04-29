import time
import threading
import psutil
import base64
import os
from fastapi import FastAPI
from pydantic import BaseModel
from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305
import uvicorn

# ChaCha20 settings
KEY_CHACHA = b'0123456789abcdef0123456789abcdef'  # 32 bytes
NONCE_SIZE = 12

app = FastAPI()

N_LOG_REQUETE = 10000
request_count = 0
is_logging = False
lock = threading.Lock()

def decrypt_message(encoded_payload: str) -> str:
    raw = base64.b64decode(encoded_payload)
    nonce = raw[:NONCE_SIZE]
    ciphertext = raw[NONCE_SIZE:]
    cipher = ChaCha20Poly1305(KEY_CHACHA)
    return cipher.decrypt(nonce, ciphertext, None).decode()

def encrypt_message(plaintext: str) -> str:
    nonce = os.urandom(NONCE_SIZE)
    cipher = ChaCha20Poly1305(KEY_CHACHA)
    ciphertext = cipher.encrypt(nonce, plaintext.encode(), None)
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

    return {"message": encrypt_message("Hello from API REST (ChaCha20)!")}

def monitor_performance():
    with open("server_metrics_rest_chacha.log", "w") as f:
        f.write("Time(s),CPU(%),RAM(%),IsLogging\n")
        while True:
            cpu = psutil.cpu_percent(interval=None)
            ram = psutil.virtual_memory().percent
            with lock:
                logging_status = is_logging
            f.write(f"{time.time()},{cpu},{ram},{logging_status}\n")
            f.flush()
            if request_count >= N_LOG_REQUETE:
                break
            time.sleep(0.5)

if __name__ == "__main__":
    threading.Thread(target=monitor_performance, daemon=True).start()
    uvicorn.run(app, host="0.0.0.0", port=8002)
