import time
import statistics
import psutil
import requests
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


NUM_REQUESTS = 10000
SERVER_URL = "https://192.168.2.182:8000/test"  # HTTPS

def benchmark_client():
    latencies = []
    start_time = time.time()
    cpu_start = psutil.cpu_percent(interval=None)
    mem_start = psutil.virtual_memory().used

    for i in range(NUM_REQUESTS):
        req_start = time.time()
        try:
            # Pour un certificat auto-signé : ne pas vérifier le certificat
            response = requests.get(SERVER_URL, verify=False)
            req_end = time.time()
            latencies.append(req_end - req_start)

            print(f"Réponse {i+1}/{NUM_REQUESTS}: {response.json()} (Latence: {latencies[-1]:.6f} sec)")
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

benchmark_client()
