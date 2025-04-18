import asyncio
import websockets
import time
import threading
import psutil
import json
import base64
from cryptography.hazmat.primitives.ciphers.aead import AESGCM, ChaCha20Poly1305

HOST = "0.0.0.0"
PORT = 8765
LOG_FILE = "ws_crypto_metrics.log"
N_MESSAGES = 10000
algo_mode = "CHACHA"  # "AES" ou "CHACHA"

SECRET_KEY_AES = b'0123456789abcdef'  # 16 bytes
SECRET_KEY_CHACHA = b'0123456789abcdef0123456789abcdef'  # 32 bytes
NONCE_SIZE = 12

data_received = 0
request_count = 0
is_logging_ws = False
lock = threading.Lock()

def monitor():
    with open(LOG_FILE, "w") as f:
        f.write("Time(s),CPU(%),RAM(%),IsLogging\n")
        start = time.time()
        while True:
            with lock:
                done = request_count >= N_MESSAGES
                logging_status = is_logging_ws
            cpu = psutil.cpu_percent()
            ram = psutil.virtual_memory().percent
            f.write(f"{time.time()-start:.2f},{cpu},{ram},{logging_status}\n")
            f.flush()
            if done:
                break
            time.sleep(0.5)

def decrypt_message(payload: dict):
    ciphertext = base64.b64decode(payload["cipher"])
    nonce = base64.b64decode(payload["nonce"])
    if payload["algo"] == "AES":
        aesgcm = AESGCM(SECRET_KEY_AES)
        return aesgcm.decrypt(nonce, ciphertext, None).decode()
    else:
        chacha = ChaCha20Poly1305(SECRET_KEY_CHACHA)
        return chacha.decrypt(nonce, ciphertext, None).decode()

async def handler(ws):
    global request_count, data_received, is_logging_ws
    print(f"[WS] Connexion acceptée, mode {algo_mode}")
    try:
        async for message in ws:
            with lock:
                request_count += 1
                if request_count == 1:
                    is_logging_ws = True
                elif request_count >= N_MESSAGES:
                    is_logging_ws = False
            payload = json.loads(message)
            plaintext = decrypt_message(payload)
            data_received += len(plaintext.encode())
            print(f"[WS] Message reçu (déchiffré) : {plaintext}")
            await ws.send("ACK")
    except websockets.exceptions.ConnectionClosed:
        print("[WS] Connexion fermée")

async def main():
    threading.Thread(target=monitor, daemon=True).start()
    print(f"[WS] Serveur ({algo_mode}) sur port {PORT}")
    async with websockets.serve(handler, HOST, PORT):
        await asyncio.Future()

if __name__ == "__main__":
    asyncio.run(main())
