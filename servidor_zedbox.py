from flask import Flask, request, jsonify
from flask_cors import CORS
import json
from datetime import datetime
import serial

app = Flask(__name__)

# CORS permisivo para desarrollo
CORS(app)

ultimo_ejercicio = {}

# -----------------------------
# CONFIGURACIÓN DEL PUERTO SERIAL (STM32)
# -----------------------------
SERIAL_PORT = "/dev/ttyACM3"   # Verifica que este sea el puerto correcto en la ZEDBOX
BAUDRATE = 115200
TIMEOUT = 1

try:
    ser = serial.Serial(port=SERIAL_PORT, baudrate=BAUDRATE, timeout=TIMEOUT)
    print(f"✅ Conexión serial establecida con STM32 en {SERIAL_PORT}")
except serial.SerialException as e:
    print(f"❌ Error al abrir el puerto serial: {e}")
    ser = None # Permitimos que el servidor corra aunque la STM32 no esté conectada

# -----------------------------
# RUTAS DE LA API
# -----------------------------
@app.route("/api/recibir", methods=["POST", "OPTIONS"])
def recibir_ejercicio():
    global ultimo_ejercicio

    # Manejar preflight manualmente
    if request.method == "OPTIONS":
        response = jsonify({"status": "ok"})
        response.headers.add("Access-Control-Allow-Origin", "*")
        response.headers.add("Access-Control-Allow-Headers", "Content-Type")
        response.headers.add("Access-Control-Allow-Methods", "POST, OPTIONS")
        return response, 200

    if not request.is_json:
        return jsonify({"error": "Se esperaba JSON"}), 400

    datos = request.get_json()
    ultimo_ejercicio = datos

    print("\n" + "="*50)
    print(f"[{datetime.now().strftime('%H:%M:%S')}] ✅ Ejercicio recibido:")
    print(json.dumps(datos, indent=2, ensure_ascii=False))
    print("="*50)

    ejecutar_ejercicio(datos)

    response = jsonify({"status": "ok", "mensaje": "Ejercicio recibido correctamente"})
    response.headers.add("Access-Control-Allow-Origin", "*")
    return response, 200


@app.route("/api/estado", methods=["GET"])
def estado():
    return jsonify({"status": "activo", "ultimo_ejercicio": ultimo_ejercicio}), 200

# -----------------------------
# LÓGICA DE EJECUCIÓN Y ENVÍO A STM32
# -----------------------------
def ejecutar_ejercicio(datos):
    ejercicio    = datos.get("ejercicio")
    repeticiones = int(datos.get("repeticiones", 0))
    descanso     = float(datos.get("descanso", 0))
    velocidad    = float(datos.get("velocidad", 0))
    modo         = datos.get("modo", "")

    # Extracción del ángulo dependiendo de la estructura del JSON
    angulo_final = 0.0
    if "angulo_flexion" in datos:
        angulo_flexion      = float(datos.get("angulo_flexion", 0))
        angulo_dorsiflexion = float(datos.get("angulo_dorsiflexion", 0))
        print(f"  → Flexión: {angulo_flexion}°  |  Dorsiflexión: {angulo_dorsiflexion}°")
        angulo_final = angulo_flexion # Seleccionamos flexión por defecto para la trama    
    else:
        angulo_final  = float(datos.get("angulo", 0))
        tobillo = datos.get("tobillo")
        print(f"  → Ángulo: {angulo_final}°  |  Tobillo: {tobillo}")

    print(f"  → Ejercicio: {ejercicio} | Reps: {repeticiones} | Descanso: {descanso}s | Vel: {velocidad} | Modo: {modo}")

    # --- TRADUCCIÓN Y ENVÍO A LA STM32 ---
    # Asignar un ID numérico al modo para el protocolo
    modo_id = 1 if "Activo" in modo else 0

    # Empaquetar en el protocolo ligero: <Angulo,Repeticiones,Velocidad,Modo>
    trama = f"<{angulo_final},{repeticiones},{velocidad},{modo_id}>"
    
    # Enviar por USB Serial
    if ser and ser.is_open:
        try:
            ser.write(trama.encode('utf-8'))
            print(f"  [>] Trama enviada a STM32: {trama}")
        except Exception as e:
            print(f"  [X] Error enviando a STM32: {e}")
    else:
        print("  [X] Puerto serial cerrado o no disponible. Trama no enviada.")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)