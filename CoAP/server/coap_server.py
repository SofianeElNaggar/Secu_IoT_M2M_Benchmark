import asyncio
import threading
import time
import psutil
from aiocoap import resource, Message, Context

# Configuration du logging des requêtes
N_LOG_REQUETE = 10000
request_count = 0
is_logging = False  # Indicateur activé à la première requête et désactivé à la nième
lock = threading.Lock()  # Protection des accès concurrents

class CoAPServer(resource.Resource):
    async def render_get(self, request):
        global request_count, is_logging
        
        with lock:
            request_count += 1
            if request_count == 1:
                is_logging = True  # Activer l'indicateur à la première requête
            elif request_count == N_LOG_REQUETE:
                is_logging = False  # Désactiver après la n-ième requête

        return Message(payload=b"Hello from Raspberry Pi!")

def monitor_performance():
    """Surveille CPU/RAM et enregistre les métriques dans un fichier."""
    with open("server_metrics.log", "w") as log_file:
        log_file.write("Time(s),CPU(%),RAM(%),IsLogging\n")
        
        while True:
            cpu = psutil.cpu_percent(interval=None)  # Non bloquant
            ram = psutil.virtual_memory().percent
            with lock:
                logging_status = is_logging  # Lire la valeur actuelle de l'indicateur
            log_file.write(f"{time.time()},{cpu},{ram},{logging_status}\n")
            log_file.flush()
            time.sleep(0.5)  # Attente sans bloquer asyncio

async def main():
    # Démarrer le monitoring dans un thread
    monitoring_thread = threading.Thread(target=monitor_performance, daemon=True)
    monitoring_thread.start()

    # Initialisation du serveur CoAP
    root = resource.Site()
    root.add_resource(('.well-known', 'core'), resource.WKCResource(root))
    root.add_resource(('test',), CoAPServer())

    context = await Context.create_server_context(root, bind=('::', 5683))
    print("Serveur CoAP démarré sur le port 5683...")

    await asyncio.get_running_loop().create_future()  # Maintient le serveur actif

asyncio.run(main())
