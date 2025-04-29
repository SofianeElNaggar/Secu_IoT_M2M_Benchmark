import time
import threading
import psutil
from fastapi import FastAPI
import uvicorn

# Configuration du logging des requêtes
N_LOG_REQUETE = 10000
request_count = 0
is_logging = False  # Activé à la première requête, désactivé après la nième
lock = threading.Lock()  # Protection des accès concurrents

app = FastAPI()

@app.get("/test")
def test_endpoint():
    global request_count, is_logging

    with lock:
        request_count += 1
        if request_count == 1:
            is_logging = True
        elif request_count == N_LOG_REQUETE:
            is_logging = False

    return {"message": "Hello from secure API REST!"}

def monitor_performance():
    """Surveille CPU/RAM et enregistre les métriques dans un fichier."""
    with open("server_metrics_rest.log", "w") as log_file:
        log_file.write("Time(s),CPU(%),RAM(%),IsLogging\n")
        
        while True:
            cpu = psutil.cpu_percent(interval=None)  # Non bloquant
            ram = psutil.virtual_memory().percent
            with lock:
                logging_status = is_logging
            log_file.write(f"{time.time()},{cpu},{ram},{logging_status}\n")
            log_file.flush()
            time.sleep(0.5)

# Lancer le monitoring dans un thread
monitoring_thread = threading.Thread(target=monitor_performance, daemon=True)
monitoring_thread.start()

if __name__ == "__main__":
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        ssl_keyfile="key.pem",      # Fichier de clé privée
        ssl_certfile="cert.pem"     # Fichier de certificat
    )
