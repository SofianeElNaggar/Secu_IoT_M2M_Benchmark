import asyncio
import websockets
import time
import statistics
import psutil

# Configuration WebSockets
HOST = "192.168.2.181"  # Remplace par l'IP du Raspberry Pi
PORT = 8765
message_count = 100  # Nombre de messages à envoyer
latency_times = []
cpu_usage = []
ram_usage = []
data_transmitted = 0

def get_system_usage():
    """Mesure la consommation CPU et RAM."""
    return psutil.cpu_percent(), psutil.virtual_memory().percent

async def websocket_client():
    """Client WebSocket qui envoie des messages et mesure la latence."""
    global data_transmitted

    try:
        async with websockets.connect(f"ws://{HOST}:{PORT}") as websocket:
            for i in range(message_count):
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

                    # Ajoutez ce code pour extraire la latence :
                    if response.startswith("ACK|"):
                        try:
                            latency = float(response.split("|")[1])
                            latency_times.append(latency)
                        except ValueError:
                            print("[Erreur] Impossible d'extraire la latence de l'ACK")
                    print(f"[WebSockets] Réponse reçue : {response}")
                    print(f"[Debug] Message envoyé : {message}")
                    print(f"[Debug] Timestamp envoyé : {send_time}, Timestamp reçu : {time.time()}")
                except websockets.exceptions.ConnectionClosedError:
                    print("[WebSockets] Erreur : Connexion fermée par le serveur.")
                    break

                await asyncio.sleep(0.5)  # Pause entre les messages

    except Exception as e:
        print(f"[WebSockets] Erreur client : {e}")

    if latency_times:
        avg_latency = statistics.mean(latency_times)
        min_latency = min(latency_times)
        max_latency = max(latency_times)
        avg_cpu = statistics.mean(cpu_usage)
        avg_ram = statistics.mean(ram_usage)
        avg_bandwidth = data_transmitted / sum(latency_times) if sum(latency_times) > 0 else 0

        print("\n[WebSockets] Résultats des tests de benchmark :")
        print(f"- Nombre de messages envoyés : {message_count}")
        print(f"- Latence moyenne : {avg_latency:.6f} sec")
        print(f"- Latence minimale : {min_latency:.6f} sec")
        print(f"- Latence maximale : {max_latency:.6f} sec")
        print(f"- Débit moyen : {avg_bandwidth:.2f} bytes/sec")
        print(f"- Consommation CPU moyenne : {avg_cpu:.2f}%")
        print(f"- Consommation RAM moyenne : {avg_ram:.2f}%")
    else:
        print("\n[WebSockets] Aucun message reçu, test échoué.")

if __name__ == "__main__":
    asyncio.run(websocket_client())
