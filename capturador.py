import cv2
import easyocr
import time
import getpass
from pathlib import Path

# --- Configurações de Caminho com Pathlib ---
USER = getpass.getuser()
USB_NAME = "usbdata"
# Caminho base: /media/usuario/usbdata/data
BASE_PATH = Path(f"/media/{USER}/{USB_NAME}/data")
SAVE_DIR = BASE_PATH / "placas_capturadas"
OUTPUT_TXT = BASE_PATH / "registro_placas.txt"

# Cria os diretórios se não existirem (parents=True permite criar /data e /placas_capturadas de uma vez)
if not SAVE_DIR.exists():
    SAVE_DIR.mkdir(parents=True, exist_ok=True)

# Configurações de Vídeo
VIDEO_PATH = "seu_video_teste.mp4" # Mude para 0 para webcam
VIDEO_OUT = str(BASE_PATH / "resultado_gravacao.avi")

# Inicializa o leitor de OCR
reader = easyocr.Reader(['en']) 

cap = cv2.VideoCapture(VIDEO_PATH)
fourcc = cv2.VideoWriter_fourcc(*'XVID')
out = cv2.VideoWriter(VIDEO_OUT, fourcc, 20.0, (int(cap.get(3)), int(cap.get(4))))

print(f"Salvando dados em: {BASE_PATH}")
print("Pressione 'q' para sair.")

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    blur = cv2.bilateralFilter(gray, 11, 17, 17)
    edged = cv2.Canny(blur, 30, 200)
    
    contours, _ = cv2.findContours(edged.copy(), cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
    contours = sorted(contours, key=cv2.contourArea, reverse=True)[:10]

    for c in contours:
        peri = cv2.arcLength(c, True)
        approx = cv2.approxPolyDP(c, 0.018 * peri, True)

        if len(approx) == 4:
            x, y, w, h = cv2.boundingRect(approx)
            placa_img = frame[y:y+h, x:x+w]

            resultado = reader.readtext(placa_img)
            
            for (bbox, text, prob) in resultado:
                if prob > 0.5:
                    texto_limpo = "".join(e for e in text if e.isalnum()).upper()
                    
                    cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                    cv2.putText(frame, texto_limpo, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

                    # --- Salvamento com Pathlib ---
                    timestamp = time.strftime("%Y%m%d-%H%M%S")
                    img_name = SAVE_DIR / f"placa_{texto_limpo}_{timestamp}.jpg"
                    
                    # cv2.imwrite espera uma string, por isso convertemos o Path
                    cv2.imwrite(str(img_name), placa_img)

                    # 'a' abre para anexar ao fim do arquivo
                    with open(OUTPUT_TXT, "a") as f:
                        f.write(f"{timestamp} - Placa: {texto_limpo}\n")
            break 

    out.write(frame)
    cv2.imshow("Monitoramento", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
out.release()
cv2.destroyAllWindows()
print(f"Processo finalizado. Registros em: {OUTPUT_TXT}")