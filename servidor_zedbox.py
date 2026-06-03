from flask import Flask, request, jsonify
from flask_cors import CORS
import json
from datetime import datetime

app = Flask(__name__)

# CORS permisivo para desarrollo
CORS(app)

ultimo_ejercicio = {}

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


def ejecutar_ejercicio(datos):
    ejercicio    = datos.get("ejercicio")
    repeticiones = int(datos.get("repeticiones", 0))
    descanso     = float(datos.get("descanso", 0))
    velocidad    = datos.get("velocidad")
    modo         = datos.get("modo")

    if "angulo_flexion" in datos:
        angulo_flexion      = float(datos.get("angulo_flexion", 0))
        angulo_dorsiflexion = float(datos.get("angulo_dorsiflexion", 0))
        print(f"  → Flexión: {angulo_flexion}°  |  Dorsiflexión: {angulo_dorsiflexion}°")
    else:
        angulo  = float(datos.get("angulo", 0))
        tobillo = datos.get("tobillo")
        print(f"  → Ángulo: {angulo}°  |  Tobillo: {tobillo}")

    print(f"  → Ejercicio: {ejercicio} | Reps: {repeticiones} | Descanso: {descanso}s | Vel: {velocidad} | Modo: {modo}")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)