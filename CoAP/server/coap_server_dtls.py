import asyncio
import threading
import time
import psutil
import os
from aiocoap import resource, Message, Context
from aiocoap.transports.tinydtls import DTLSClientConnection
print("Backend DTLS utilisé :", DTLSClientConnection)

# Clé PSK partagée

print("DTLS library:", os.environ.get("AIOCOAP_DTLS_LIBRARY"))
print("AIOCOAP_DTLS_LIBRARY:", os.environ.get("AIOCOAP_DTLS_LIBRARY"))
print("AIocoap_DTLS_PSK_IDENTITY:", os.environ.get("AIocoap_DTLS_PSK_IDENTITY"))

N_LOG_REQUETE = 10000
request_count = 0
is_logging = False
lock = threading.Lock()

class CoAPServer(resource.Resource):
    async def render_get(self, request):
        global request_count, is_logging
        context = await Context.create_server_context(root, bind=('::', 5684))  # Port DTLS = 5684

        with lock:
            request_count += 1
            if request_count == 1:
                is_logging = True
            elif request_count == N_LOG_REQUETE:
                is_logging = False

        return Message(payload=b"Hello from Raspberry Pi (secure)!")

def monitor_performance():
    with open("server_metrics.log", "w") as log_file:
        log_file.write("Time(s),CPU(%),RAM(%),IsLogging\n")
        
        while True:
            cpu = psutil.cpu_percent(interval=None)
            ram = psutil.virtual_memory().percent
            with lock:
                logging_status = is_logging
            log_file.write(f"{time.time()},{cpu},{ram},{logging_status}\n")
            log_file.flush()
            time.sleep(0.5)

async def main():
    monitoring_thread = threading.Thread(target=monitor_performance, daemon=True)
    monitoring_thread.start()

    root = resource.Site()
    root.add_resource(('.well-known', 'core'), resource.WKCResource(root))
    root.add_resource(('test',), CoAPServer())

    context = await Context.create_server_context(root, bind=('::', 5684))  # Port DTLS = 5684
    print("Serveur CoAPS démarré sur le port 5684 (DTLS)...")

    await asyncio.get_running_loop().create_future()

asyncio.run(main())
