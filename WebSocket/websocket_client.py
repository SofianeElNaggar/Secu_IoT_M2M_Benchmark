import asyncio
import websockets
import time
import statistics
import ssl
import psutil

HOST = "192.168.2.182"  # IP du Raspberry Pi
PORT = 8766
USE_TLS = True  # WSS activé
MESSAGE_COUNT = 10000

cpu_usage = []
ram_usage = []
data_sent = 0
start_time = None
end_time = None

def get_system_usage():
    return psutil.cpu_percent(), psutil.virtual_memory().percent

async def websocket_client():
    global data_sent, start_time, end_time

    # Configuration TLS
    ssl_context = None
    if USE_TLS:
        ssl_context = ssl.create_default_context(ssl.Purpose.SERVER_AUTH)
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE
        ssl_context.options |= ssl.OP_NO_TLSv1 | ssl.OP_NO_TLSv1_1

    scheme = "wss" if USE_TLS else "ws"
    uri = f"{scheme}://{HOST}:{PORT}"

    try:
        async with websockets.connect(uri, ssl=ssl_context) as websocket:
            print(f"[Client] Connexion établie à {uri}")
            start_time = time.time()

            for i in range(MESSAGE_COUNT):
                cpu, ram = get_system_usage()
                cpu_usage.append(cpu)
                ram_usage.append(ram)
                message = f"Message {i}|{time.time()}"
                await websocket.send(message)
                data_sent += len(message.encode())

                response = await websocket.recv()

            end_time = time.time()

    except Exception as e:
        print(f"[Client] Erreur : {e}")
        return

    # Résumé
    total_duration = end_time - start_time if end_time else 0
    avg_cpu = statistics.mean(cpu_usage) if cpu_usage else 0
    avg_ram = statistics.mean(ram_usage) if ram_usage else 0
    throughput = data_sent / total_duration if total_duration > 0 else 0

    print("\n--- Résumé Benchmark ---")
    print(f"Protocole : {'WSS (TLS 1.3)' if USE_TLS else 'WS'}")
    print(f"Messages envoyés : {MESSAGE_COUNT}")
    print(f"Durée totale : {total_duration:.2f}s")
    print(f"Débit : {throughput/1024:.2f} Ko/s")
    print(f"CPU moyen : {avg_cpu:.2f}%")
    print(f"RAM moyen : {avg_ram:.2f}%")

if __name__ == "__main__":
    asyncio.run(websocket_client())