import cv2
import easyocr
import numpy as np

class Detector:
    def __init__(self, car_cascade_path='cars.xml'):
        self.car_cascade = cv2.CascadeClassifier(car_cascade_path)
        # Tenta carregar o cascade de placa (pode ser o russo que já vem no opencv)
        # Ou um genérico se disponível.
        self.plate_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_russian_plate_number.xml')
        self.reader = easyocr.Reader(['en']) # 'pt' seria melhor se disponível, mas 'en' funciona para placas
        
    def detect_vehicles(self, frame):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        cars = self.car_cascade.detectMultiScale(gray, 1.1, 3)
        return cars

    def detect_and_ocr_plate(self, vehicle_img):
        gray_vehicle = cv2.cvtColor(vehicle_img, cv2.COLOR_BGR2GRAY)
        plates = self.plate_cascade.detectMultiScale(gray_vehicle, 1.1, 4)
        
        results = []
        for (px, py, pw, ph) in plates:
            plate_roi = vehicle_img[py:py+ph, px:px+pw]
            # OCR
            ocr_res = self.reader.readtext(plate_roi)
            if ocr_res:
                # Pega o texto com maior probabilidade
                best_text = max(ocr_res, key=lambda x: x[2])
                if best_text[2] > 0.3: # Threshold de confiança
                    results.append({
                        'text': best_text[1].upper().replace(" ", ""),
                        'confidence': best_text[2],
                        'bbox': (px, py, pw, ph),
                        'roi': plate_roi
                    })
        return results

    def preprocess_plate(self, plate_img):
        # Opcional: Melhora a imagem da placa para o OCR
        gray = cv2.cvtColor(plate_img, cv2.COLOR_BGR2GRAY)
        gray = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
        return gray
