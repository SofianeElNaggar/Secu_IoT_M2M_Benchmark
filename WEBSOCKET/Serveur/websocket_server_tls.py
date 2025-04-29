import asyncio
import websockets
import time
import threading
import psutil
import ssl

HOST = "0.0.0.0"
PORT = 8766
WS_LOG_FILE = "ws_tls_server_metrics.log"
is_logging_ws = False
ws_request_count = 0
N_MESSAGES = 10000
lock = threading.Lock()

def monitor_ws_performance():
    with open(WS_LOG_FILE, "w") as f:
        f.write("Time(s),CPU(%),RAM(%),IsLogging\n")
        start = time.time()
        while True:
            with lock:
                logging_status = is_logging_ws
            cpu = psutil.cpu_percent()
            ram = psutil.virtual_memory().percent
            f.write(f"{time.time()-start},{cpu},{ram},{logging_status}\n")
            f.flush()
            if not logging_status and ws_request_count >= N_MESSAGES:
                break
            time.sleep(0.5)

async def websocket_handler(websocket, path=None):
    global ws_request_count, is_logging_ws
    print("[WSS] Connexion acceptée")
    try:
        async for message in websocket:
            with lock:
                ws_request_count += 1
                if ws_request_count == 1:
                    is_logging_ws = True
                elif ws_request_count == N_MESSAGES:
                    is_logging_ws = False
            print(f"[WSS] Message reçu : {message}")
            await websocket.send(f"ACK|{message}")
    except websockets.exceptions.ConnectionClosedError:
        print("[WSS] Connexion fermée par le client.")

async def main():
    threading.Thread(target=monitor_ws_performance, daemon=True).start()
    
    # Configuration TLS 1.3
    ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ssl_context.minimum_version = ssl.TLSVersion.TLSv1_3
    ssl_context.maximum_version = ssl.TLSVersion.TLSv1_3
    ssl_context.load_cert_chain(certfile="cert.pem", keyfile="key.pem")
    
    print(f"[WSS] Serveur TLS 1.3 lancé sur {HOST}:{PORT}")
    async with websockets.serve(websocket_handler, HOST, PORT, ssl=ssl_context):
        await asyncio.Future()

if __name__ == "__main__":
    asyncio.run(main())