# Bingo en Vivo - Laicado Nazareth

Un juego de bingo interactivo desarrollado en Python con Pygame, diseñado para transmisiones en vivo en YouTube. Permite sortear balotas, validar cartones y mostrar resúmenes en tiempo real.

## Características

- **Interfaz gráfica completa**: Pantalla completa con diseño atractivo.
- **Sorteo de balotas**: Del 1 al 75, con historial organizado por letras (B/I/N/G/O).
- **Validación de figuras**: Soporta múltiples figuras de bingo (línea horizontal, O, L, cuadrado, bingo completo, etc.).
- **Modo resumen**: Vista organizada de todas las balotas jugadas.
- **Validación de cartones**: Ingresa el número de cartón y verifica si cumple la figura actual.
- **Imágenes resaltadas**: Genera visualizaciones de cartones con celdas resaltadas según la figura.

## Requisitos

- Python 3.7+
- Pygame
- Pillow (PIL)
- Tesseract OCR (opcional, para procesamiento de imágenes futuro)

## Instalación

1. Clona este repositorio:
   ```bash
   git clone https://github.com/lucasmillos161212-wq/Bingo.git
   cd Bingo
   ```

2. Instala las dependencias:
   ```bash
   pip install pygame pillow
   ```

3. Instala Tesseract OCR desde [aquí](https://github.com/UB-Mannheim/tesseract/wiki) si planeas usar OCR.

4. Asegúrate de que `cartones.json` esté en la raíz del proyecto con los datos de los cartones.

## Uso

1. Ejecuta el juego:
   ```bash
   python main.py
   ```

2. **Controles**:
   - **SORTEAR**: Saca una nueva balota.
   - **RESUMEN**: Muestra todas las balotas jugadas organizadas por letra.
   - **VALIDAR**: Ingresa el número de cartón (hasta 3 dígitos) y presiona Enter para validar.
   - **Teclas 1-9**: Cambia la figura actual (1: Línea Horizontal, 2: Primera Fila, etc.).
   - **ESC**: Vuelve al menú principal o sale del juego.
   - **REINICIAR**: Reinicia el juego completo.

3. En modo validación, se genera una imagen resaltada en `temp/resultado.png` mostrando las celdas válidas en verde y las inválidas en rojo.

## Estructura del Proyecto

- `main.py`: Archivo principal del juego.
- `cartones.json`: Datos de los cartones en formato JSON.
- `cartones/`: Carpeta con imágenes de los cartones (carton_001.jpg, etc.).
- `temp/`: Carpeta para archivos temporales (imágenes generadas).
- `procesar_cartones.py`: Script auxiliar para procesar cartones (si es necesario).

## Figuras Soportadas

1. Línea Horizontal
2. Primera Fila
3. Última Fila
4. Columna B
5. Columna O
6. O (bordes)
7. L (columna izquierda + fila inferior)
8. Cuadrado (esquinas)
9. Bingo Completo

## Desarrollo

- El juego usa Pygame para la interfaz gráfica.
- Los cartones se cargan desde `cartones.json` como matrices 5x5.
- La validación compara las balotas jugadas con las posiciones requeridas por cada figura.

## Contribución

Si quieres contribuir:
1. Haz un fork del repositorio.
2. Crea una rama para tu feature: `git checkout -b feature/nueva-funcion`.
3. Haz commit de tus cambios: `git commit -m 'Agrega nueva función'`.
4. Push a la rama: `git push origin feature/nueva-funcion`.
5. Abre un Pull Request.

## Licencia

Este proyecto está bajo la Licencia MIT. Ver `LICENSE` para más detalles.

## Contacto

Para preguntas o soporte, contacta al desarrollador o abre un issue en GitHub.