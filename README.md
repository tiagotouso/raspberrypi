# Monitoramento de Veículos e Placas com GPS (Raspberry Pi)

Este projeto captura imagens de carros e placas, registra a posição GPS e salva os dados em um arquivo CSV, além de gravar o vídeo da webcam.

## Funcionalidades
- **Detecção de Veículos**: Identifica carros no frame e desenha um retângulo azul.
- **Captura de Placas**: Localiza a placa dentro da área do carro e realiza OCR (EasyOCR).
- **Integração GPS**: Lê coordenadas em tempo real via porta serial (NMEA).
- **Armazenamento**:
  - Imagens dos carros em `data/cars/`.
  - Imagens das placas em `data/plates/`.
  - Log completo em `data/capturas.csv`.
  - Vídeo da sessão em `data/monitoramento.avi`.
- **Estabilidade**: Thread separada para GPS e cache de detecção para evitar duplicatas.

## Instalação

Recomendamos o uso do `uv` para gerenciar as dependências:

```bash
uv sync
```

As principais dependências são:
- `opencv-contrib-python`
- `easyocr`
- `pyserial`
- `pandas` (opcional, usado `csv` nativo para leveza)

## Como Usar

1. Conecte sua Webcam e o Módulo GPS.
2. Verifique a porta serial do GPS em `main.py` (padrão: `/dev/ttyUSB0`).
3. Execute o script principal:

```bash
python main.py
```

Pressione **'q'** para encerrar o sistema com segurança.

## Estrutura do Projeto
- `main.py`: Loop principal e integração.
- `detector.py`: Lógica de visão computacional (Carros e Placas).
- `gps_handler.py`: Leitura assíncrona do GPS.
- `cars.xml`: Modelo Haar Cascade para detecção de veículos.
- `data/`: Pasta onde todos os dados capturados são salvos.
