import random
import os
from PIL import Image, ImageDraw, ImageFont

# Rutas
ruta_salida = r"C:\Users\ACER\Documents\Bingo\Laicado\Cartones"
ruta_fondo = r"C:\Users\ACER\Documents\Bingo\Laicado\images\imagen_fondo.png"
os.makedirs(ruta_salida, exist_ok=True)

def generar_carton_bingo():
    rangos = {
        "B": range(1, 15),
        "I": range(16, 30),
        "N": range(31, 45),
        "G": range(46, 60),
        "O": range(61, 75)
    }
    carton = {}
    for letra, rango in rangos.items():
        numeros = random.sample(list(rango), 5)
        carton[letra] = numeros
    return carton

def dibujar_carton(carton, numero, fondo):
    # Crear lienzo grande
    img = Image.new("RGB", (850, 1100), "white")

    # Fondo más claro (marca de agua)
    fondo_img = Image.open(fondo).convert("RGBA")
    fondo_img = fondo_img.resize((850, 1100))
    alpha = fondo_img.split()[3].point(lambda p: int(p * 0.2))  # opacidad reducida
    fondo_img.putalpha(alpha)
    img.paste(fondo_img, (0, 0), fondo_img)

    draw = ImageDraw.Draw(img)

    # Fuentes
    font_title = ImageFont.truetype("arialbd.ttf", 40)
    font_text = ImageFont.truetype("arial.ttf", 28)

    # Encabezado
    draw.text((img.width//2 - 150, 30), f"Cartón N° {numero}", font=font_title, fill="black")
    draw.text((img.width//2 - 250, 80), "Pro Fondos obras sociales Laicado Nazareth", font=font_text, fill="black")

    # Letras BINGO
    letras = ["B","I","N","G","O"]
    for i, letra in enumerate(letras):
        draw.text((120 + i*140, 150), letra, font=font_title, fill="black")

    # Dibujar cuadrícula y números
    cell_w, cell_h = 120, 120
    start_x, start_y = 100, 200
    for fila in range(5):
        for col, letra in enumerate(letras):
            x0 = start_x + col*cell_w
            y0 = start_y + fila*cell_h
            x1 = x0 + cell_w
            y1 = y0 + cell_h
            # Cuadro
            draw.rectangle([x0, y0, x1, y1], outline="black", width=2)
            # Número centrado
            valor = carton[letra][fila]
            text = str(valor)
            bbox = draw.textbbox((0,0), text, font=font_text)
            w, h = bbox[2]-bbox[0], bbox[3]-bbox[1]
            draw.text((x0 + (cell_w-w)//2, y0 + (cell_h-h)//2), text, font=font_text, fill="black")

    return img

# Generar 200 cartones en JPG
for i in range(1, 201):
    carton = generar_carton_bingo()
    img = dibujar_carton(carton, numero=i, fondo=ruta_fondo)
    nombre_archivo = os.path.join(ruta_salida, f"carton_{i:03}.jpg")
    img.save(nombre_archivo, "JPEG")