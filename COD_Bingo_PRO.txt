import pygame
import random
import os
import pytesseract
import cv2
import numpy as np
import json
from PIL import Image, ImageDraw

# =========================================
# CONFIGURACION
# =========================================

pygame.init()

pantalla = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
ANCHO, ALTO = pantalla.get_size()

pygame.display.set_caption("Bingo YouTube - Laicado Nazareth")

clock = pygame.time.Clock()

# Ruta Tesseract (ajusta si la tienes en otra carpeta)
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# =========================================
# COLORES
# =========================================

NEGRO       = (10, 10, 15)
BLANCO      = (255, 255, 255)
AZUL_OSCURO = (15, 30, 60)
AZUL        = (40, 90, 180)
AZUL_CLARO  = (80, 150, 255)
VERDE       = (0, 210, 120)
ROJO        = (230, 60, 60)
AMARILLO    = (255, 210, 40)
GRIS        = (35, 35, 40)
GRIS_CLARO  = (70, 70, 75)
NARANJA     = (255, 140, 0)
MORADO      = (120, 0, 180)

# =========================================
# FUENTES
# =========================================

fuente_titulo  = pygame.font.SysFont("arial", 48, bold=True)
fuente_grande  = pygame.font.SysFont("arial", 110, bold=True)
fuente_media   = pygame.font.SysFont("arial", 32, bold=True)
fuente_pequena = pygame.font.SysFont("arial", 24)

# =========================================
# VARIABLES DEL JUEGO
# =========================================

numeros_disponibles = list(range(1, 76))
random.shuffle(numeros_disponibles)

balotas_jugadas    = []
balota_actual      = None

FIGURAS = [
    "LINEA HORIZONTAL",
    "PRIMERA FILA",
    "ULTIMA FILA",
    "COLUMNA B",
    "COLUMNA O",
    "O",
    "L",
    "CUADRADO",
    "BINGO COMPLETO"
]
figura_index       = 6      # empieza en L
figura_actual      = FIGURAS[figura_index]

modo_resumen       = False
modo_validacion    = False
carton_validando   = ""
escribiendo_carton = False

# =========================================
# COORDENADAS DE LA GRILLA EN EL JPG
# Medidas exactas del carton_001.jpg (850x1100)
# =========================================

GRILLA_X_INICIO = 101
GRILLA_Y_INICIO = 201
ANCHO_CELDA     = 119
ALTO_CELDA      = 119

# =========================================
# CARTONES (se llenan por JSON)
# =========================================

cartones = {}

# =========================================
# CARTONES (se llenan desde JSON)
# =========================================

cartones = {}

def cargar_cartones_json():
    ruta = r"C:\Users\ACER\Documents\Bingo\cartones.json"
    try:
        with open(ruta, "r", encoding="utf-8") as f:
            data = json.load(f)
            # Se asume que el JSON tiene la misma estructura que el diccionario esperado
            for clave, matriz in data.items():
                cartones[clave] = matriz
            print(f"Se cargaron {len(cartones)} cartones desde {ruta}")
    except Exception as e:
        print(f"Error cargando cartones desde JSON: {e}")

# Llamada inicial
cargar_cartones_json()

# =========================================
# BOTONES — posiciones relativas al tamaño de pantalla
# =========================================

def hacer_botones():
    global boton_sortear, boton_resumen, boton_validar, boton_volver, boton_reiniciar
    cx = ANCHO // 2
    boton_sortear   = pygame.Rect(cx - 430, ALTO - 90, 260, 65)
    boton_resumen   = pygame.Rect(cx - 130, ALTO - 90, 260, 65)
    boton_validar   = pygame.Rect(cx + 170, ALTO - 90, 260, 65)
    boton_volver    = pygame.Rect(30, 20, 180, 50)
    boton_reiniciar = pygame.Rect(ANCHO - 250, 20, 200, 55)

hacer_botones()

# =========================================
# FUNCIONES AUXILIARES
# =========================================

def obtener_letra(numero):
    if   1 <= numero <= 15: return "B"
    elif 16 <= numero <= 30: return "I"
    elif 31 <= numero <= 45: return "N"
    elif 46 <= numero <= 60: return "G"
    else:                    return "O"

def dibujar_boton(rect, texto, color):
    pygame.draw.rect(pantalla, color, rect, border_radius=12)
    txt = fuente_media.render(texto, True, BLANCO)
    pantalla.blit(txt, (
        rect.x + rect.width  // 2 - txt.get_width()  // 2,
        rect.y + rect.height // 2 - txt.get_height() // 2
    ))

def dibujar_volver():
    pygame.draw.rect(pantalla, GRIS_CLARO, boton_volver, border_radius=10)
    txt = fuente_pequena.render("← VOLVER", True, BLANCO)
    pantalla.blit(txt, (
        boton_volver.x + boton_volver.width  // 2 - txt.get_width()  // 2,
        boton_volver.y + boton_volver.height // 2 - txt.get_height() // 2
    ))

# =========================================
# VALIDACION DE FIGURAS
# =========================================

def validar_figura(id_carton, figura):
    if id_carton not in cartones:
        return False
    carton  = cartones[id_carton]
    jugadas = set(balotas_jugadas)

    def m(f, c):
        return carton[f][c] in jugadas

    if figura == "LINEA HORIZONTAL":
        return any(all(m(f, c) for c in range(5)) for f in range(5))
    elif figura == "PRIMERA FILA":
        return all(m(0, c) for c in range(5))
    elif figura == "ULTIMA FILA":
        return all(m(4, c) for c in range(5))
    elif figura == "COLUMNA B":
        return all(m(f, 0) for f in range(5))
    elif figura == "COLUMNA O":
        return all(m(f, 4) for f in range(5))
    elif figura == "O":
        return all(
            m(f, c) for f in range(5) for c in range(5)
            if f == 0 or f == 4 or c == 0 or c == 4
        )
    elif figura == "L":
        col_izq  = all(m(f, 0) for f in range(5))
        fila_inf = all(m(4, c) for c in range(5))
        col_der  = all(m(f, 4) for f in range(5))
        fila_sup = all(m(0, c) for c in range(5))
        return (col_izq and fila_inf) or (col_der and fila_inf) or \
               (col_izq and fila_sup) or (col_der and fila_sup)
    elif figura == "CUADRADO":
        return all(m(f, c) for f, c in [(0,0),(0,4),(4,0),(4,4)])
    elif figura == "BINGO COMPLETO":
        return all(m(f, c) for f in range(5) for c in range(5))
    return False

# =========================================
# GENERAR IMAGEN RESALTADA
# =========================================

def generar_carton_resaltado(id_carton, figura):
    try:
        ruta   = f"C:\\Users\\ACER\\Documents\\Bingo\\cartones\\carton_{id_carton}.jpg"
        imagen = Image.open(ruta).copy().convert("RGBA")
        carton = cartones[id_carton]
        jugadas= set(balotas_jugadas)

        # --- Definir posiciones activas según la figura ---
        posiciones_figura = []
        if figura == "LINEA HORIZONTAL":
            posiciones_figura = [(2, c) for c in range(5)]
        elif figura == "PRIMERA FILA":
            posiciones_figura = [(0, c) for c in range(5)]
        elif figura == "ULTIMA FILA":
            posiciones_figura = [(4, c) for c in range(5)]
        elif figura == "COLUMNA B":
            posiciones_figura = [(f, 0) for f in range(5)]
        elif figura == "COLUMNA O":
            posiciones_figura = [(f, 4) for f in range(5)]
        elif figura == "O":
            posiciones_figura = [(f, c) for f in range(5) for c in range(5)
                                 if f in (0,4) or c in (0,4)]
        elif figura == "L":
            posiciones_figura = [(f,0) for f in range(5)] + [(4,c) for c in range(5)]
        elif figura == "CUADRADO":
            posiciones_figura = [(0,0),(0,4),(4,0),(4,4)]
        elif figura == "BINGO COMPLETO":
            posiciones_figura = [(f,c) for f in range(5) for c in range(5)]

        # --- Pintar celdas ---
        for fila in range(5):
            for col in range(5):
                numero = carton[fila][col]
                if numero in jugadas:
                    x1 = GRILLA_X_INICIO + col  * ANCHO_CELDA
                    y1 = GRILLA_Y_INICIO + fila * ALTO_CELDA
                    x2 = x1 + ANCHO_CELDA
                    y2 = y1 + ALTO_CELDA
                    overlay = Image.new("RGBA", imagen.size, (0, 0, 0, 0))
                    od = ImageDraw.Draw(overlay)

                    # Verde si pertenece a la figura, rojo si no
                    if (fila, col) in posiciones_figura:
                        color = (0, 220, 0, 110)   # verde
                        borde = (0, 200, 0)
                    else:
                        color = (220, 0, 0, 110)   # rojo
                        borde = (200, 0, 0)

                    od.rectangle([x1, y1, x2, y2], fill=color)
                    imagen = Image.alpha_composite(imagen, overlay)
                    ImageDraw.Draw(imagen).rectangle([x1, y1, x2, y2], outline=borde, width=6)

        os.makedirs("temp", exist_ok=True)
        salida = "temp/resultado.png"
        imagen.convert("RGB").save(salida)
        return salida
    except Exception as e:
        print(f"Error generando cartón resaltado: {e}")
        return 

# =========================================
# MINIATURA DE FIGURA
# =========================================

def dibujar_miniatura_figura(ox, oy, figura):
    tam     = 38
    espacio = 48
    for fila in range(5):
        for col in range(5):
            activa = False
            if   figura == "LINEA HORIZONTAL" and fila == 2: activa = True
            elif figura == "PRIMERA FILA"     and fila == 0: activa = True
            elif figura == "ULTIMA FILA"      and fila == 4: activa = True
            elif figura == "COLUMNA B"        and col  == 0: activa = True
            elif figura == "COLUMNA O"        and col  == 4: activa = True
            elif figura == "O" and (fila in (0,4) or col in (0,4)): activa = True
            elif figura == "L" and (col == 0 or fila == 4): activa = True
            elif figura == "CUADRADO" and (fila,col) in [(0,0),(0,4),(4,0),(4,4)]: activa = True
            elif figura == "BINGO COMPLETO": activa = True
            color = VERDE if activa else GRIS_CLARO
            pygame.draw.rect(
                pantalla, color,
                (ox + col*espacio, oy + fila*espacio, tam, tam),
                border_radius=6
            )

# =========================================
# PANTALLA PRINCIPAL
# =========================================

def dibujar_principal():
    pantalla.fill(NEGRO)

    cx = ANCHO // 2

    # --- Título ---
    titulo = fuente_titulo.render("BINGO EN VIVO — Laicado Nazareth", True, AMARILLO)
    pantalla.blit(titulo, (cx - titulo.get_width() // 2, 12))

    # --- Panel balota actual ---
    panel_x = cx - 370
    panel_w = 740
    pygame.draw.rect(pantalla, AZUL_OSCURO, (panel_x, 75, panel_w, 310), border_radius=25)
    pygame.draw.rect(pantalla, AZUL_CLARO,  (panel_x, 75, panel_w, 310), width=3, border_radius=25)

    lbl = fuente_media.render("BALOTA ACTUAL", True, BLANCO)
    pantalla.blit(lbl, (cx - lbl.get_width() // 2, 95))

    if balota_actual:
        letra = obtener_letra(balota_actual)
        pygame.draw.circle(pantalla, AZUL,     (cx, 255), 110)
        pygame.draw.circle(pantalla, AMARILLO, (cx, 255), 110, 4)
        txt_l = fuente_media.render(letra, True, AMARILLO)
        txt_n = fuente_grande.render(str(balota_actual), True, BLANCO)
        pantalla.blit(txt_l, (cx - txt_l.get_width() // 2, 165))
        pantalla.blit(txt_n, (cx - txt_n.get_width() // 2, 205))

    # --- Historial izquierdo ---
    pygame.draw.rect(pantalla, GRIS,       (20, 70, 290, ALTO - 110), border_radius=22)
    pygame.draw.rect(pantalla, AZUL_CLARO, (20, 70, 290, ALTO - 110), width=2, border_radius=22)

    hist_lbl = fuente_media.render("HISTORIAL", True, AMARILLO)
    pantalla.blit(hist_lbl, (165 - hist_lbl.get_width() // 2, 85))

    y = 135
    for numero in balotas_jugadas[-24:][::-1]:
        letra_h = obtener_letra(numero)
        txt_h   = fuente_pequena.render(f"{letra_h} - {numero}", True, BLANCO)
        pantalla.blit(txt_h, (50, y))
        y += 28

    # --- Figura ---
    fig_txt = fuente_media.render(f"FIGURA: {figura_actual}", True, VERDE)
    pantalla.blit(fig_txt, (cx - fig_txt.get_width() // 2, 400))

    ayuda = fuente_pequena.render("Teclas 1-9 para cambiar figura", True, GRIS_CLARO)
    pantalla.blit(ayuda, (cx - ayuda.get_width() // 2, 440))

    # --- Últimas 5 balotas ---
    ultimas = balotas_jugadas[-5:]
    x = cx - 300
    for n in ultimas:
        letra_u = obtener_letra(n)
        pygame.draw.circle(pantalla, AZUL,     (x, 540), 52)
        pygame.draw.circle(pantalla, AMARILLO, (x, 540), 52, 3)
        tl = fuente_pequena.render(letra_u, True, AMARILLO)
        tn = fuente_media.render(str(n),    True, BLANCO)
        pantalla.blit(tl, (x - tl.get_width() // 2, 506))
        pantalla.blit(tn, (x - tn.get_width() // 2, 530))
        x += 150

    # --- Total balotas ---
    total = fuente_pequena.render(
        f"Balotas jugadas: {len(balotas_jugadas)} / 75", True, GRIS_CLARO)
    pantalla.blit(total, (cx - total.get_width() // 2, 608))

    # --- Campo ingreso cartón ---
    color_borde = AZUL_CLARO if escribiendo_carton else GRIS_CLARO
    pygame.draw.rect(pantalla, AZUL_OSCURO, (cx - 210, 635, 420, 55), border_radius=12)
    pygame.draw.rect(pantalla, color_borde, (cx - 210, 635, 420, 55), width=3, border_radius=12)
    prompt = f"Cartón: {carton_validando}{'|' if escribiendo_carton else ''}"
    pt = fuente_media.render(prompt, True, BLANCO)
    pantalla.blit(pt, (cx - pt.get_width() // 2, 647))

    hint = fuente_pequena.render(
        "Clic en VALIDAR y escribe el número del cartón", True, GRIS_CLARO)
    pantalla.blit(hint, (cx - hint.get_width() // 2, 700))

    # --- Panel figura (derecha) ---
    panel_fig_x = ANCHO - 330
    pygame.draw.rect(pantalla, GRIS,       (panel_fig_x, 70, 300, 420), border_radius=22)
    pygame.draw.rect(pantalla, AZUL_CLARO, (panel_fig_x, 70, 300, 420), width=2, border_radius=22)
    tit_fig = fuente_media.render("FIGURA", True, BLANCO)
    pantalla.blit(tit_fig, (panel_fig_x + 150 - tit_fig.get_width() // 2, 85))
    dibujar_miniatura_figura(panel_fig_x + 15, 130, figura_actual)

    # --- Panel BINGO derecha (últimas 10 por letra) ---
    pygame.draw.rect(pantalla, GRIS,       (panel_fig_x, 505, 300, ALTO - 560), border_radius=22)
    pygame.draw.rect(pantalla, AZUL_CLARO, (panel_fig_x, 505, 300, ALTO - 560), width=2, border_radius=22)

    columnas = {"B": [], "I": [], "N": [], "G": [], "O": []}
    for n in balotas_jugadas:
        columnas[obtener_letra(n)].append(n)

    cx2 = panel_fig_x + 12
    for letra in ["B", "I", "N", "G", "O"]:
        lbl2 = fuente_pequena.render(letra, True, AMARILLO)
        pantalla.blit(lbl2, (cx2, 515))
        cy2 = 548
        ultimos = sorted(columnas[letra])[-10:]
        for num in ultimos:
            t = fuente_pequena.render(str(num), True, BLANCO)
            pantalla.blit(t, (cx2, cy2))
            cy2 += 24
        cx2 += 57

    # --- Botones ---
    dibujar_boton(boton_sortear,   "SORTEAR",   VERDE)
    dibujar_boton(boton_resumen,   "RESUMEN",   AZUL)
    dibujar_boton(boton_validar,   "VALIDAR",   ROJO)
    dibujar_boton(boton_reiniciar, "REINICIAR", MORADO)

# =========================================
# PANTALLA RESUMEN
# =========================================

def dibujar_resumen():
    pantalla.fill((15, 15, 40))
    dibujar_volver()

    titulo = fuente_titulo.render("RESUMEN OFICIAL DE BALOTAS", True, AMARILLO)
    pantalla.blit(titulo, (ANCHO // 2 - titulo.get_width() // 2, 25))

    pygame.draw.rect(pantalla, GRIS, (40, 105, ANCHO - 80, ALTO - 170), border_radius=22)

    columnas = {"B": [], "I": [], "N": [], "G": [], "O": []}
    for n in balotas_jugadas:
        columnas[obtener_letra(n)].append(n)

    colores = {"B": AZUL, "I": VERDE, "N": ROJO, "G": NARANJA, "O": MORADO}
    x = 110
    paso = (ANCHO - 160) // 5
    for letra in ["B", "I", "N", "G", "O"]:
        enc = fuente_grande.render(letra, True, colores[letra])
        pantalla.blit(enc, (x, 118))
        y = 235
        for numero in sorted(columnas[letra]):
            pygame.draw.rect(pantalla, colores[letra],
                             (x - 10, y - 6, 115, 46), border_radius=10)
            txt = fuente_media.render(str(numero), True, BLANCO)
            pantalla.blit(txt, (x + 18, y))
            y += 56
        x += paso

    total = fuente_media.render(
        f"Total balotas jugadas: {len(balotas_jugadas)} / 75", True, BLANCO)
    pantalla.blit(total, (ANCHO // 2 - total.get_width() // 2, ALTO - 55))

# =========================================
# PANTALLA VALIDACION
# =========================================

def dibujar_validacion():
    pantalla.fill((5, 5, 30))
    dibujar_volver()

    titulo = fuente_titulo.render("VALIDACIÓN OFICIAL", True, VERDE)
    pantalla.blit(titulo, (ANCHO // 2 - titulo.get_width() // 2, 12))

    # Panel balotas jugadas (izquierda)
    pygame.draw.rect(pantalla, GRIS, (20, 75, 300, ALTO - 100), border_radius=20)
    lbl = fuente_media.render("BALOTAS", True, AMARILLO)
    pantalla.blit(lbl, (170 - lbl.get_width() // 2, 88))

    columnas = {"B": [], "I": [], "N": [], "G": [], "O": []}
    for n in balotas_jugadas:
        columnas[obtener_letra(n)].append(n)

    cx = 32
    for letra in ["B", "I", "N", "G", "O"]:
        enc = fuente_pequena.render(letra, True, AMARILLO)
        pantalla.blit(enc, (cx, 128))
        cy = 160
        ultimos = sorted(columnas[letra])[-10:]
        for num in ultimos:
            t = fuente_pequena.render(str(num), True, BLANCO)
            pantalla.blit(t, (cx, cy))
            cy += 25
        cx += 56

    # Imagen cartón (centro-derecha)
    clave = carton_validando.zfill(3)
    if clave in cartones:
        ruta_img = generar_carton_resaltado(clave, figura_actual)
        if ruta_img:
            try:
                imagen  = pygame.image.load(ruta_img)
                iw, ih  = imagen.get_size()
                max_h   = ALTO - 160
                max_w   = ANCHO - 380
                escala  = min(max_w / iw, max_h / ih)
                imagen  = pygame.transform.scale(
                    imagen, (int(iw * escala), int(ih * escala)))
                img_x = 340 + (ANCHO - 380 - int(iw * escala)) // 2
                pantalla.blit(imagen, (img_x, 75))
            except Exception as e:
                print(f"Error cargando imagen: {e}")

        valido  = validar_figura(clave, figura_actual)
        color_r = VERDE if valido else ROJO
        texto_r = f"{'✅ BINGO VÁLIDO' if valido else '❌ BINGO INVÁLIDO'}  —  {figura_actual}"
        res = fuente_titulo.render(texto_r, True, color_r)
        pantalla.blit(res, (ANCHO // 2 - res.get_width() // 2, ALTO - 65))

        info = fuente_media.render(f"Cartón N° {clave}", True, BLANCO)
        pantalla.blit(info, (ANCHO - 280, 80))
    else:
        aviso = fuente_media.render(
            f"Cartón '{clave}' no está en el diccionario", True, ROJO)
        pantalla.blit(aviso, (ANCHO // 2 - aviso.get_width() // 2, ALTO // 2))

# =========================================
# LOOP PRINCIPAL
# =========================================

running = True

while running:
    clock.tick(60)

    for evento in pygame.event.get():

        if evento.type == pygame.QUIT:
            running = False

        if evento.type == pygame.KEYDOWN:

            # Cambio de figura con teclas 1-9
            if   evento.key == pygame.K_1: figura_actual = FIGURAS[0]
            elif evento.key == pygame.K_2: figura_actual = FIGURAS[1]
            elif evento.key == pygame.K_3: figura_actual = FIGURAS[2]
            elif evento.key == pygame.K_4: figura_actual = FIGURAS[3]
            elif evento.key == pygame.K_5: figura_actual = FIGURAS[4]
            elif evento.key == pygame.K_6: figura_actual = FIGURAS[5]
            elif evento.key == pygame.K_7: figura_actual = FIGURAS[6]
            elif evento.key == pygame.K_8: figura_actual = FIGURAS[7]
            elif evento.key == pygame.K_9: figura_actual = FIGURAS[8]

            # ESC — salir de pantalla completa o volver al menú
            elif evento.key == pygame.K_ESCAPE:
                if modo_resumen or modo_validacion:
                    modo_resumen       = False
                    modo_validacion    = False
                    escribiendo_carton = False
                else:
                    running = False   # ESC en pantalla principal cierra el juego

            # Escritura del número de cartón
            if escribiendo_carton:
                if evento.key == pygame.K_RETURN:
                    if carton_validando != "":
                        modo_validacion    = True
                    escribiendo_carton = False
                elif evento.key == pygame.K_BACKSPACE:
                    carton_validando = carton_validando[:-1]
                else:
                    if len(carton_validando) < 3 and evento.unicode.isdigit():
                        carton_validando += evento.unicode

        if evento.type == pygame.MOUSEBUTTONDOWN:
            mouse = pygame.mouse.get_pos()

            # Botón volver
            if (modo_resumen or modo_validacion) and boton_volver.collidepoint(mouse):
                modo_resumen       = False
                modo_validacion    = False
                escribiendo_carton = False
                continue

            if not modo_resumen and not modo_validacion:

                if boton_sortear.collidepoint(mouse):
                    if numeros_disponibles:
                        numero         = numeros_disponibles.pop()
                        balota_actual  = numero
                        balotas_jugadas.append(numero)

                if boton_resumen.collidepoint(mouse):
                    modo_resumen = True

                if boton_validar.collidepoint(mouse):
                    carton_validando   = ""
                    escribiendo_carton = True

                if boton_reiniciar.collidepoint(mouse):
                    numeros_disponibles = list(range(1, 76))
                    random.shuffle(numeros_disponibles)
                    balotas_jugadas.clear()
                    balota_actual = None
                    figura_actual = FIGURAS[6]
                    modo_resumen = False
                    modo_validacion = False
                    escribiendo_carton = False

    # Dibujar pantalla activa
    if   modo_resumen:    dibujar_resumen()
    elif modo_validacion: dibujar_validacion()
    else:                 dibujar_principal()

    pygame.display.update()

pygame.quit()
