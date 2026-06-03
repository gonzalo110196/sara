import serial
import time

# -----------------------------
# CONFIGURACIÓN DEL PUERTO
# -----------------------------
SERIAL_PORT = "/dev/ttyACM3"   # cambia si es ttyUSB0
BAUDRATE = 115200
TIMEOUT = 1# segundos

# -----------------------------
# INICIALIZACIÓN
# -----------------------------
try:
    ser = serial.Serial(
        port=SERIAL_PORT,
        baudrate=BAUDRATE,
        timeout=TIMEOUT
    )
    time.sleep(2)  # tiempo para que la conexión se estabilice
    print("Conectado a la STM32")
except serial.SerialException as e:
    print(f"Error al abrir el puerto serial: {e}")
    exit()

# -----------------------------
# LECTURA DE DATOS
# -----------------------------
def leer_datos_stm32():
    """
    Espera una línea tipo:
    ax1,ay1,az1,gx1,gy1,gz1,
    ax2,ay2,az2,gx2,gy2,gz2,
    ax3,ay3,az3,gx3,gy3,gz3,
    fsr1,fsr2
    """
    try:
        line = ser.readline().decode('utf-8').strip()

        if not line:
            return None

        datos = line.split(",")

        # ahora esperamos 20 datos
        if len(datos) != 20:
            print("Paquete incompleto:", line)
            return None

        datos = list(map(float, datos))

        ax1, ay1, az1, gx1, gy1, gz1, \
        ax2, ay2, az2, gx2, gy2, gz2, \
        ax3, ay3, az3, gx3, gy3, gz3, \
        fsr1, fsr2 = datos

        return {
            "imu1": {"ax": ax1, "ay": ay1, "az": az1, "gx": gx1, "gy": gy1, "gz": gz1},
            "imu2": {"ax": ax2, "ay": ay2, "az": az2, "gx": gx2, "gy": gy2, "gz": gz2},
            "imu3": {"ax": ax3, "ay": ay3, "az": az3, "gx": gx3, "gy": gy3, "gz": gz3},
            "fsr": {"fsr1": fsr1, "fsr2": fsr2}
        }

    except Exception as e:
        print("Error al leer datos:", e)
        return None


# -----------------------------
# LOOP PRINCIPAL
# -----------------------------
if __name__ == "__main__":
    print("Esperando datos de la STM32...\n")

    while True:
        datos = leer_datos_stm32()
        if datos:
            print(datos)
