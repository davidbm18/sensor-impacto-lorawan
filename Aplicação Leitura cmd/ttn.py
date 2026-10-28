import json
import paho.mqtt.client as mqtt

# Parâmetros de ligação à TTN
BROKER = "eu1.cloud.thethings.network"
PORT = 8883
APP_ID = "tentar"
API_KEY = "NNSXS.XWQLVT4JFZMFZEWL7M2URNJZM5YHZ3ZSMHBMTCY.IA63DDI3YKV22FTDXTU26SUJLUI2IAN2BWVHXRDYIWORC3N4FLLA"

# Lista com os tópicos exatos de cada um dos dispositivos
TOPICOS = [
    f"v3/{APP_ID}@ttn/devices/milesight-qualidade-ar/up",
    f"v3/{APP_ID}@ttn/devices/dragino-soil/up"
]

def on_connect(client, userdata, flags, reason_code, properties=None):
    if reason_code == 0:
        print(f"Ligado ao broker {BROKER}")
        for topico in TOPICOS:
            client.subscribe(topico)
            print(f"Subscrito: {topico}")
    else:
        print(f"Erro na ligação: {reason_code}")

def on_message(client, userdata, msg):
    try:
        data = json.loads(msg.payload.decode("utf-8"))
        
        device = data.get("end_device_ids", {}).get("device_id", "desconhecido")
        received_at = data.get("received_at", "")
        uplink = data.get("uplink_message", {})
        decoded = uplink.get("decoded_payload", {})
        
        rx_meta = uplink.get("rx_metadata", [])
        if rx_meta:
            meta = rx_meta[0]
            rssi = meta.get("rssi", "N/A")
            snr = meta.get("snr", "N/A")
            gateway = meta.get("gateway_ids", {}).get("gateway_id", "N/A")
        else:
            rssi, snr, gateway = "N/A", "N/A", "N/A"

        print(f"\n--- Mensagem de {device} ({received_at}) ---")
        print(f"GW: {gateway} | RSSI: {rssi} dBm | SNR: {snr} dB")

        if device == "milesight-qualidade-ar":
            print(f"  CO2: {decoded.get('co2')} ppm")
            print(f"  Temperatura: {decoded.get('temperature')} °C")
            print(f"  Humidade: {decoded.get('humidity')} %RH")
            print(f"  Pressão: {decoded.get('pressure')} hPa")
            print(f"  Bateria: {decoded.get('battery')} %")

        elif device == "dragino-soil":
            print(f"  Humidade solo: {decoded.get('water_SOIL')} %")
            print(f"  Temp. solo: {decoded.get('temp_SOIL')} °C")
            print(f"  Condutividade: {decoded.get('conduct_SOIL')} µS/cm")
            print(f"  Temp. sonda: {decoded.get('temp_DS18B20')} °C")
            print(f"  Tensão bateria: {decoded.get('BatV')} V")

        else:
            print(f"  Dados: {decoded}")

    except Exception as e:
        print(f"Erro ao processar mensagem: {e}")

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)

client.username_pw_set(username=f"{APP_ID}@ttn", password=API_KEY)
client.tls_set()

client.on_connect = on_connect
client.on_message = on_message

print("A ligar à TTN...")
client.connect(BROKER, PORT, keepalive=60)
client.loop_forever()
