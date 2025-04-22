import asyncio
import time
import statistics
import psutil
import threading
import os
from aiocoap import *

# Config
NUM_REQUESTS = 10000
SERVER_URI = "coap://192.168.2.182/test"
METRICS_FILE = "coap_client_metrics.log"

# Suivi des métriques
latencies = []
cpu_usage = []
ram_usage = []
data_received = 0
is_logging_coap = False
lock = threading.Lock()

def monitor_coap_performance():
    with open(METRICS_FILE, "w") as f:
        f.write("Time(s),CPU(%),RAM(%),IsLogging\n")
        start = time.time()
        while True:
            with lock:
                logging_status = is_logging_coap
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

async def benchmark_client():
    global data_received, is_logging_coap
    protocol = await Context.create_client_context()
    print(f"[Client] Connexion à {SERVER_URI}")
    threading.Thread(target=monitor_coap_performance, daemon=True).start()
    start_time = time.time()

    for i in range(NUM_REQUESTS):
        with lock:
            if i == 0:
                is_logging_coap = True
            elif i == NUM_REQUESTS - 1:
                is_logging_coap = False

        req_start = time.time()
        request = Message(code=GET, uri=SERVER_URI)

        try:
            response = await protocol.request(request).response
            req_end = time.time()
            latency = req_end - req_start
            latencies.append(latency)
            data_received += len(response.payload)

            print(f"Réponse {i+1}/{NUM_REQUESTS}: {response.payload.decode()} (Latence: {latency:.6f} sec)")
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

asyncio.run(benchmark_client())
