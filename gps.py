import serial
import csv
import time
import getpass
from datetime import datetime
from pathlib import Path

# --- Configurações ---
SERIAL_PORT = '/dev/ttyUSB0'
BAUD_RATE = 4800
USER = getpass.getuser()
USB_NAME = "usbdata"
BASE_PATH = Path(f"/media/{USER}/{USB_NAME}")
FILE_PATH = BASE_PATH / "gps_data.csv"

def get_gps(ser):
    """
    Lê a porta serial e retorna um dicionário com dados processados
    ou None se os dados não estiverem prontos/válidos.
    """
    line = ser.readline().decode('ascii', errors='replace').strip()
    
    if line.startswith('$GPRMC'):
        parts = line.split(',')
        # O protocolo NMEA $GPRMC tem posições fixas para os dados
        # Exemplo: $GPRMC,hhmmss.ss,A,llll.ll,a,yyyyy.yy,a,v.v,d.d,ddmmyy,,,e*hh
        if len(parts) > 9 and parts[2] == 'A':  # 'A' significa Status Ativo/Válido
            return {
                'raw': line,
                'status': 'Válido',
                'lat_raw': parts[3],
                'lat_dir': parts[4],
                'lon_raw': parts[5],
                'lon_dir': parts[6],
                'velocidade_knots': parts[7],
                'data': parts[9]
            }
        else:
            return {'raw': line, 'status': 'Sem Sinal/Inválido'}
            
    return None

def setup_csv():
    if not BASE_PATH.exists():
        print(f"Erro: Pendrive '{USB_NAME}' não encontrado.")
        return False
    
    if not FILE_PATH.exists():
        with open(FILE_PATH, mode='w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(['Timestamp', 'Status', 'Latitude', 'Longitude', 'Raw_NMEA'])
    return True

def run_logger():
    if not setup_csv():
        return

    try:
        ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
        print(f"Log iniciado em: {FILE_PATH}")
        
        while True:
            gps_data = get_gps(ser)
            
            if gps_data:
                timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                
                # Salvando no CSV
                with open(FILE_PATH, mode='a', newline='') as file:
                    writer = csv.writer(file)
                    writer.writerow([
                        timestamp, 
                        gps_data.get('status'),
                        f"{gps_data.get('lat_raw')}{gps_data.get('lat_dir')}",
                        f"{gps_data.get('lon_raw')}{gps_data.get('lon_dir')}",
                        gps_data.get('raw')
                    ])
                
                print(f"[{timestamp}] Status: {gps_data['status']} | Lat: {gps_data.get('lat_raw')}")
            
            time.sleep(0.5)

    except KeyboardInterrupt:
        print("\nEncerrado.")
    except Exception as e:
        print(f"Erro: {e}")
    finally:
        if 'ser' in locals() and ser.is_open:
            ser.close()

if __name__ == "__main__":
    
    run_logger()