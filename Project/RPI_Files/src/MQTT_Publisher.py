import json
import time
import paho.mqtt.client as mqtt


class MQTTPublisher:

    def __init__(self, broker_ip="localhost", port=1883, topic="trafic/carrefour1/stats",
                 client_id="raspberrypi_carrefour1", publish_interval=1.0):
        """
        broker_ip        : adresse du broker (localhost si le broker tourne sur la même machine que ce script)
        topic             : canal MQTT sur lequel les statistiques sont publiées
        publish_interval  : intervalle minimum en secondes entre deux publications
                             (évite de spammer le broker à chaque frame, ex: 30x/seconde)
        """
        self.topic = topic
        self.publish_interval = publish_interval
        self._last_publish = 0.0
        self._connected = False

        self.client = mqtt.Client(client_id=client_id)
        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect

        try:
            self.client.connect(broker_ip, port, keepalive=60)
        except Exception as e:
            print(f"MQTT: impossible de se connecter au broker ({broker_ip}:{port}) -> {e}")
            raise

        # loop_start() lance un thread en arrière-plan qui gère la connexion MQTT
        # (reconnexion, envoi des messages, etc.) sans bloquer la boucle principale du pipeline
        self.client.loop_start()

    def _on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            self._connected = True
            print("MQTT: connecté au broker.")
        else:
            print(f"MQTT: échec de connexion, code {rc}")

    def _on_disconnect(self, client, userdata, rc):
        self._connected = False
        print("MQTT: déconnecté du broker.")

    def publish_stats(self, frame_index, vehicule_number, density, speeds):
        """
        À appeler à chaque frame depuis la boucle principale (comme exporter.exporting_csv).
        La publication réelle est throttlée en interne par publish_interval.
        """
        now = time.time()
        if now - self._last_publish < self.publish_interval:
            return
        self._last_publish = now

        avg_speed = round(sum(speeds.values()) / len(speeds), 1) if speeds else 0

        payload = {
            "frame": frame_index,
            "vehicle_count": vehicule_number,
            "density_veh_m2": round(density, 5),
            "avg_speed_kmh": avg_speed,
            "vehicles": speeds,      # detail : {tracker_id: vitesse_kmh}
            "timestamp": now
        }

        self.client.publish(self.topic, json.dumps(payload), qos=0)

    def close(self):
        self.client.loop_stop()
        self.client.disconnect()
