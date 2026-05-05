import cv2
import time
import csv
from datetime import datetime
from pathlib import Path
from gps_handler import GPSHandler
from detector import Detector

# Configurações
SAVE_DIR = Path("data")
CARS_DIR = SAVE_DIR / "cars"
PLATES_DIR = SAVE_DIR / "plates"
LOG_FILE = SAVE_DIR / "capturas.csv"
VIDEO_OUT = SAVE_DIR / "monitoramento.avi"

# Cria diretórios
CARS_DIR.mkdir(parents=True, exist_ok=True)
PLATES_DIR.mkdir(parents=True, exist_ok=True)

def setup_csv():
    if not LOG_FILE.exists():
        with open(LOG_FILE, mode='w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['Timestamp', 'Latitude', 'Longitude', 'Placa', 'Confianca', 'Carro_Img', 'Placa_Img'])

def main():
    print("Iniciando Sistema de Monitoramento...")
    setup_csv()
    
    # Inicializa Componentes
    gps = GPSHandler(port='/dev/ttyUSB0') # Mude para COMx no Windows se necessário
    gps.start()
    
    detector = Detector()
    
    # Inicializa Webcam
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Erro: Não foi possível abrir a webcam.")
        return

    # Configura Gravação de Vídeo
    fourcc = cv2.VideoWriter_fourcc(*'XVID')
    frame_width = int(cap.get(3))
    frame_height = int(cap.get(4))
    out_video = cv2.VideoWriter(str(VIDEO_OUT), fourcc, 10.0, (frame_width, frame_height))

    # Cache para evitar capturas duplicadas da mesma placa em sequência
    last_plates = {} # {placa: timestamp}
    CACHE_DURATION = 10 # Segundos para ignorar a mesma placa

    print("Sistema Rodando. Pressione 'q' para sair.")

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            # Obter dados GPS
            gps_data = gps.get_data()
            
            # Detecção de Veículos
            cars = detector.detect_vehicles(frame)
            
            current_time = time.time()

            for (x, y, w, h) in cars:
                # Marcar Carro
                cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 0, 0), 2)
                
                # Região do Carro para busca de placa
                car_roi = frame[y:y+h, x:x+w]
                
                # Detecção e OCR de Placa
                plates = detector.detect_and_ocr_plate(car_roi)
                
                for plate in plates:
                    placa_texto = plate['text']
                    
                    # Verifica se a placa já foi capturada recentemente
                    if placa_texto in last_plates:
                        if current_time - last_plates[placa_texto] < CACHE_DURATION:
                            continue # Ignora se capturada há pouco tempo
                    
                    last_plates[placa_texto] = current_time

                    p_x, p_y, p_w, p_h = plate['bbox']
                    # Desenhar na imagem principal (ajustando coordenadas relativas ao carro)
                    cv2.rectangle(frame, (x + p_x, y + p_y), (x + p_x + p_w, y + p_y + p_h), (0, 255, 0), 2)
                    cv2.putText(frame, plate['text'], (x + p_x, y + p_y - 10), 
                                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

                    # Salvar dados se uma placa for encontrada com confiança razoável
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
                    
                    car_filename = f"car_{timestamp}.jpg"
                    plate_filename = f"plate_{plate['text']}_{timestamp}.jpg"
                    
                    cv2.imwrite(str(CARS_DIR / car_filename), car_roi)
                    cv2.imwrite(str(PLATES_DIR / plate_filename), plate['roi'])
                    
                    # Registrar no CSV
                    with open(LOG_FILE, mode='a', newline='', encoding='utf-8') as f:
                        writer = csv.writer(f)
                        writer.writerow([
                            gps_data['timestamp'],
                            gps_data['lat'],
                            gps_data['lon'],
                            plate['text'],
                            f"{plate['confidence']:.2f}",
                            car_filename,
                            plate_filename
                        ])
                    
                    print(f"Detectado: {plate['text']} em Lat: {gps_data['lat']} Lon: {gps_data['lon']}")

            # Gravar frame no vídeo
            out_video.write(frame)
            
            # Mostrar monitoramento (opcional, pode ser pesado no Pi, mas o usuário pediu)
            cv2.imshow("Monitoramento Raspberry Pi", frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    except KeyboardInterrupt:
        print("Interrompido pelo usuário.")
    finally:
        # Cleanup
        cap.release()
        out_video.release()
        gps.stop()
        cv2.destroyAllWindows()
        print("Sistema finalizado com sucesso.")

if __name__ == "__main__":
    main()
