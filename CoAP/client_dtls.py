import asyncio
import time
import statistics
import psutil
from aiocoap import *

NUM_REQUESTS = 1
SERVER_URI = "coaps://192.168.2.181:5684/test"

from aiocoap.credentials import CredentialsMap
print("Credentials loaded:", CredentialsMap()._credentials)

async def benchmark_client():
    protocol = await Context.create_client_context()
    latencies = []
    start_time = time.time()
    cpu_start = psutil.cpu_percent(interval=None)
    mem_start = psutil.virtual_memory().used

    for i in range(NUM_REQUESTS):
        req_start = time.time()
        request = Message(code=GET, uri=SERVER_URI)

        try:
            response = await protocol.request(request).response
            req_end = time.time()
            latencies.append(req_end - req_start)

            print(f"Réponse {i+1}/{NUM_REQUESTS}: {response.payload.decode()} (Latence: {latencies[-1]:.6f} sec)")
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

asyncio.run(benchmark_client())
