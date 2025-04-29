# websocket_server.py
import asyncio
import websockets
import time
import threading
import psutil

# Configuration du serveur
HOST = "0.0.0.0"
PORT = 8765
WS_LOG_FILE = "ws_server_metrics.log"
is_logging_ws = False
ws_request_count = 0
N_MESSAGES = 10000
lock = threading.Lock()

# Fonction de monitoring CPU/RAM
def monitor_ws_performance():
    with open(WS_LOG_FILE, "w") as f:
        f.write("Time(s),CPU(%),RAM(%),IsLogging\n")
        start = time.time()
        while True:
            with lock:
                logging_status = is_logging_ws
                count = ws_request_count
            cpu = psutil.cpu_percent()
            ram = psutil.virtual_memory().percent
            elapsed = time.time() - start
            f.write(f"{elapsed},{cpu},{ram},{logging_status}\n")
            f.flush()
            if not logging_status and count >= N_MESSAGES:
                break
            time.sleep(0.5)

# Handler WebSocket
async def websocket_handler(websocket, path=None):
    global ws_request_count, is_logging_ws
    try:
        async for message in websocket:
            with lock:
                ws_request_count += 1
                if ws_request_count == 1:
                    is_logging_ws = True
                elif ws_request_count == N_MESSAGES:
                    is_logging_ws = False
            print(f"[WebSocket] Message reçu : {message}")
            await websocket.send(f"ACK|{message}")
    except websockets.exceptions.ConnectionClosedError:
        print("[WebSocket] Connexion fermée par le client.")

# Lancement du serveur
async def main():
    threading.Thread(target=monitor_ws_performance, daemon=True).start()
    print(f"[WebSocket] Serveur lancé sur {HOST}:{PORT}")
    async with websockets.serve(websocket_handler, HOST, PORT):
        await asyncio.Future()  # Maintient le serveur actif

if __name__ == "__main__":
    asyncio.run(main())
 