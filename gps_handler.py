import serial
import threading
import time
from datetime import datetime

class GPSHandler:
    def __init__(self, port='/dev/ttyUSB0', baudrate=4800, timeout=1):
        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self.running = False
        self.current_data = {
            'status': 'Desconectado',
            'lat': None,
            'lon': None,
            'timestamp': None,
            'raw': None
        }
        self.thread = None
        self.lock = threading.Lock()

    def start(self):
        self.running = True
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join(timeout=2)

    def _run(self):
        ser = None
        while self.running:
            try:
                if ser is None or not ser.is_open:
                    ser = serial.Serial(self.port, self.baudrate, timeout=self.timeout)
                    print(f"GPS: Conectado na porta {self.port}")

                line = ser.readline().decode('ascii', errors='replace').strip()
                if line.startswith('$GPRMC'):
                    parts = line.split(',')
                    if len(parts) > 9:
                        status = 'Válido' if parts[2] == 'A' else 'Sem Sinal'
                        lat = f"{parts[3]}{parts[4]}" if parts[3] else None
                        lon = f"{parts[5]}{parts[6]}" if parts[5] else None
                        
                        with self.lock:
                            self.current_data = {
                                'status': status,
                                'lat': lat,
                                'lon': lon,
                                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                                'raw': line
                            }
            except Exception as e:
                with self.lock:
                    self.current_data['status'] = f"Erro: {str(e)}"
                if ser:
                    ser.close()
                ser = None
                time.sleep(5) # Espera antes de tentar reconectar
            
            time.sleep(0.1)

    def get_data(self):
        with self.lock:
            return self.current_data.copy()

if __name__ == "__main__":
    # Teste simples
    gps = GPSHandler(port='COM3') # Ajuste para sua porta de teste
    gps.start()
    try:
        for _ in range(10):
            print(gps.get_data())
            time.sleep(1)
    finally:
        gps.stop()
