# Instruções para Rodar no Raspberry Pi 3

O seu projeto utiliza **EasyOCR** e **OpenCV**, que são pesados para os 1GB de RAM do Raspberry Pi 3. Siga estas instruções para garantir que o programa não trave por falta de memória.

## 1. Configuração do Sistema (config.txt)
O arquivo que ajustei (`raspberrypi 3 config.txt`) contém as configurações de hardware ideais.
1. Insira o cartão SD no seu PC Windows.
2. Abra a partição chamada `boot`.
3. Renomeie o arquivo atual `config.txt` para `config.txt.bak` (backup).
4. Copie o conteúdo do arquivo `raspberrypi 3 config.txt` que está no seu pendrive para um novo arquivo chamado `config.txt` na partição `boot` do SD.

## 2. Aumentar a Memória Swap (CRUCIAL)
O Raspberry Pi 3 tem apenas 1GB de RAM. O EasyOCR precisa de mais para carregar os modelos. Recomendo aumentar o swap para 2GB:

```bash
sudo dphys-swapfile swapoff
sudo nano /etc/dphys-swapfile
# Mude CONF_SWAPSIZE para 2048
sudo dphys-swapfile setup
sudo dphys-swapfile swapon
```

## 3. Instalação de Dependências de Sistema
O OpenCV no Linux (Raspberry Pi OS) exige algumas bibliotecas extras. Rode este comando antes de iniciar:

```bash
sudo apt-get update
sudo apt-get install -y libatlas-base-dev libhdf5-dev libqt5gui5 libqt5test5 libjasper-dev libqtgui4 libqt4-test libgl1-mesa-glx
```

## 4. Rodando o Programa
Se você estiver usando o `uv`, basta rodar:
```bash
chmod +x start.sh
./start.sh
```

**Nota sobre Performance:**
- A primeira execução do EasyOCR vai demorar para baixar os modelos (requer internet).
- No RPi 3, a detecção de cada placa pode levar de 2 a 5 segundos. Não se assuste se o vídeo parecer "travado" durante o processamento do OCR.
