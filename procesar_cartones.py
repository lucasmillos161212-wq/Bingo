import cv2
import pytesseract
import json
import os
import numpy as np

print("🔧 Procesador de Cartones para Bingo\n")

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# Configuración de coordenadas
GRILLA_X_INICIO = 101
GRILLA_Y_INICIO = 201
ANCHO_CELDA     = 119
ALTO_CELDA      = 119

def leer_carton_ocr(ruta):
    img = cv2.imread(ruta)
    if img is None:
        print(f"❌ No se pudo leer {ruta}")
        return None

    gris = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    gris = cv2.convertScaleAbs(gris, alpha=1.8, beta=-30)
    
    binaria = cv2.adaptiveThreshold(
        gris, 255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY_INV,
        21, 7
    )

    kernel = np.ones((2, 2), np.uint8)
    binaria = cv2.dilate(binaria, kernel, iterations=1)

    matriz = []
    for fila in range(5):
        fila_nums = []
        for col in range(5):
            x1 = GRILLA_X_INICIO + col * ANCHO_CELDA
            y1 = GRILLA_Y_INICIO + fila * ALTO_CELDA
            x2 = x1 + ANCHO_CELDA
            y2 = y1 + ALTO_CELDA

            celda = binaria[y1:y2, x1:x2]

            h, w = celda.shape
            margin = int(h * 0.15)
            celda = celda[margin:h-margin, margin:w-margin]

            config = r'--psm 7 --oem 3 -c tessedit_char_whitelist=0123456789'
            texto = pytesseract.image_to_string(celda, config=config).strip()
            texto = "".join(c for c in texto if c.isdigit())

            if not texto:
                config2 = r'--psm 8 -c tessedit_char_whitelist=0123456789'
                texto2 = pytesseract.image_to_string(celda, config=config2).strip()
                texto2 = "".join(c for c in texto2 if c.isdigit())
                if texto2:
                    texto = texto2

            num = int(texto) if texto else 0
            fila_nums.append(num)
        matriz.append(fila_nums)
    return matriz


# ==================== PROCESAMIENTO ====================
carpeta = "cartones"
cartones = {}

print(f"📂 Procesando cartones de la carpeta: {carpeta}")
archivos = [f for f in os.listdir(carpeta) if f.lower().endswith(".jpg")]
total = len(archivos)

print(f"Total de archivos JPG encontrados: {total}\n")

for i, archivo in enumerate(archivos, 1):
    nombre = archivo.replace("carton_", "").replace(".jpg", "").zfill(3)
    ruta = os.path.join(carpeta, archivo)
    
    print(f"Procesando {i}/{total}: {archivo} → Cartón {nombre}")
    matriz = leer_carton_ocr(ruta)
    
    if matriz and len(matriz) == 5 and len(matriz[0]) == 5:
        cartones[nombre] = matriz
    else:
        print(f"⚠️  Problema con {archivo}")

# Guardar en JSON
with open("cartones.json", "w", encoding="utf-8") as f:
    json.dump(cartones, f, indent=2)

print("\n" + "="*70)
print(f"✅ ¡PROCESO TERMINADO!")
print(f"   {len(cartones)} cartones procesados correctamente")
print(f"   Archivo 'cartones.json' creado exitosamente")
print("="*70)