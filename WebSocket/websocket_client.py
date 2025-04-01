import asyncio
import websockets
import time
import statistics
import psutil

# Configuration WebSockets
HOST = "192.168.2.181"  # Remplace par l'IP du Raspberry Pi
PORT = 8765
message_count = 10000  # Nombre de messages à envoyer
cpu_usage = []
ram_usage = []
data_transmitted = 0

def get_system_usage():
    """Mesure la consommation CPU et RAM."""
    return psutil.cpu_percent(), psutil.virtual_memory().percent

async def websocket_client():
    """Client WebSocket qui envoie des messages et collecte les données de performance."""
    global data_transmitted

    try:
        async with websockets.connect(f"ws://{HOST}:{PORT}") as websocket:
            for i in range(message_count):
                # Obtenir l'usage CPU et RAM
                cpu, ram = get_system_usage()
                cpu_usage.append(cpu)
                ram_usage.append(ram)
                send_time = time.time()

                message = f"Test message {i}|{send_time}"
                data_transmitted += len(message)
                await websocket.send(message)

                try:
                    response = await websocket.recv()
                    print(f"[WebSockets] Réponse reçue : {response}")
                except websockets.exceptions.ConnectionClosedError:
                    print("[WebSockets] Connexion fermée par le serveur.")
                    break

    except Exception as e:
        print(f"[WebSockets] Erreur client : {e}")

    # Calcul des statistiques
    avg_cpu = statistics.mean(cpu_usage)
    avg_ram = statistics.mean(ram_usage)
    min_cpu = min(cpu_usage)
    max_cpu = max(cpu_usage)
    min_ram = min(ram_usage)
    max_ram = max(ram_usage)

    print("\n[WebSockets] Résumé des performances :")
    print(f"- Utilisation CPU moyenne : {avg_cpu:.2f}%")
    print(f"- Utilisation CPU min : {min_cpu:.2f}%")
    print(f"- Utilisation CPU max : {max_cpu:.2f}%")
    print(f"- Utilisation RAM moyenne : {avg_ram:.2f}%")
    print(f"- Utilisation RAM min : {min_ram:.2f}%")
    print(f"- Utilisation RAM max : {max_ram:.2f}%")

if __name__ == "__main__":
    asyncio.run(websocket_client())
