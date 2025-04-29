import time
import statistics
import psutil
import requests
import threading
import urllib3

# Supprimer les warnings liés à HTTPS auto-signé
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Config
NUM_REQUESTS = 10000
SERVER_URL = "https://192.168.2.111:8003/test"
METRICS_FILE = "rest_client_tls_metrics.log"

# Monitoring
latencies = []
cpu_usage = []
ram_usage = []
data_received = 0
is_logging_rest = False
lock = threading.Lock()

def monitor_rest_performance():
    with open(METRICS_FILE, "w") as f:
        f.write("Time(s),CPU(%),RAM(%),IsLogging\n")
        start = time.time()
        while True:
            with lock:
                logging_status = is_logging_rest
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

def benchmark_client():
    global data_received, is_logging_rest
    print(f"[Client] Connexion à {SERVER_URL}")
    threading.Thread(target=monitor_rest_performance, daemon=True).start()
    start_time = time.time()

    for i in range(NUM_REQUESTS):
        with lock:
            if i == 0:
                is_logging_rest = True
            elif i == NUM_REQUESTS - 1:
                is_logging_rest = False

        req_start = time.time()
        try:
            response = requests.get(SERVER_URL, verify=False)
            req_end = time.time()
            latency = req_end - req_start
            latencies.append(latency)
            data_received += len(response.content)

            print(f"Réponse {i+1}/{NUM_REQUESTS}: {response.json()} (Latence: {latency:.6f} sec)")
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

benchmark_client()
