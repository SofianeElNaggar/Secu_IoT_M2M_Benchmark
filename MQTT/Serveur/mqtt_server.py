import paho.mqtt.client as mqtt
import time
import threading
import psutil

TOPIC = "test/mqtt"
MQTT_LOG_FILE = "mqtt_server_metrics.log"
is_logging_mqtt = False
mqtt_request_count = 0
N_MESSAGES = 10000
lock = threading.Lock()

def monitor_mqtt_performance():
    with open(MQTT_LOG_FILE, "w") as f:
        f.write("Time(s),CPU(%),RAM(%),IsLogging\n")
        start_time = time.time()
        while True:
            with lock:
                logging_status = is_logging_mqtt
                current_count = mqtt_request_count
            cpu = psutil.cpu_percent()
            ram = psutil.virtual_memory().percent
            elapsed = time.time() - start_time
            f.write(f"{elapsed},{cpu},{ram},{logging_status}\n")
            f.flush()
            if not logging_status and current_count >= N_MESSAGES:
                break
            time.sleep(0.5)

def mqtt_on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("[MQTT] Connecté au broker")
        client.subscribe(TOPIC)
    else:
        print(f"[MQTT] Connexion échouée : {rc}")

def mqtt_on_message(client, userdata, msg):
    global mqtt_request_count, is_logging_mqtt
    with lock:
        mqtt_request_count += 1
        if mqtt_request_count == 1:
            is_logging_mqtt = True
        elif mqtt_request_count >= N_MESSAGES:
            is_logging_mqtt = False
    print(f"[MQTT] Message reçu : {msg.payload.decode()}")

def start_mqtt_logger():
    threading.Thread(target=monitor_mqtt_performance, daemon=True).start()
    client = mqtt.Client()
    client.on_connect = mqtt_on_connect
    client.on_message = mqtt_on_message
    client.connect("localhost", 1883, 60)
    client.loop_forever()

if __name__ == "__main__":
    start_mqtt_logger()
