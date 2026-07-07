import os
import sys
import textwrap
from datetime import datetime
import pandas as pd
from PIL import Image, ImageDraw, ImageFont

def obtener_ruta_raiz():
    """Retorna la ruta raíz del proyecto, manejando si se ejecuta desde Python o compilado."""
    if getattr(sys, 'frozen', False):
        # Estamos en un ejecutable empaquetado por PyInstaller
        # sys.executable es .../compilado_actualizador/Casino_Actualizador/Casino_Actualizador.exe
        dir_exe = os.path.dirname(os.path.abspath(sys.executable))
        return os.path.abspath(os.path.join(dir_exe, "..", ".."))
    else:
        # Estamos en desarrollo con el script de Python
        dir_actual = os.path.dirname(os.path.abspath(__file__))
        return os.path.abspath(os.path.join(dir_actual, ".."))


def cargar_minuta(tipo):
    """Carga el Excel y el fondo correspondiente desde la carpeta local GenImagen."""
    if getattr(sys, 'frozen', False):
        # En producción compilada, el Excel y fondo están en GenImagen al lado del ejecutable
        dir_exe = os.path.dirname(os.path.abspath(sys.executable))
        base_dir = os.path.join(dir_exe, 'GenImagen')
    else:
        raiz = obtener_ruta_raiz()
        base_dir = os.path.join(raiz, 'GenImagen')
    
    if tipo == 'normal':
        ruta_excel = os.path.join(base_dir, 'minuta_normal.xlsx')
        ruta_fondo = os.path.join(base_dir, 'fondoMenu.jpg')
        campos = [
            ('Principal', '#FF6B6B'),
            ('Alternativo', '#FF8C42'),
            ('Hipocalorica', '#F39C12'),
            ('Acompanamiento', '#2ECC71'),
            ('Postre/Jugo', '#00BCD4'),
        ]
        titulo = 'MENÚ DEL DÍA'
        subtitulo = 'MENÚ NORMAL'
    else:
        ruta_excel = os.path.join(base_dir, 'minuta_sandwich.xlsx')
        ruta_fondo = os.path.join(base_dir, 'fondoSandwich.jpg')
        campos = [
            ('Sandwich 1', '#FF6B6B'),
            ('Sandwich 2', '#FF8C42'),
            ('Acompanamiento', '#2ECC71'),
        ]
        titulo = 'MINUTA SÁNDWICH'
        subtitulo = 'SÁNDWICH DEL DÍA'

    if not os.path.exists(ruta_excel):
        raise FileNotFoundError(f'No se encontró el Excel en: {ruta_excel}')
    
    df = pd.read_excel(ruta_excel)
    df['Fecha'] = pd.to_datetime(df['Fecha']).dt.strftime('%Y-%m-%d')
    return ruta_fondo, df, campos, titulo, subtitulo

def dibujar_texto_con_contorno(draw, posicion, texto, fuente, fill, outline_fill='black', outline_width=0):
    """Dibuja texto con una sombra paralela (drop shadow) sutil para mejorar el contraste sin bordes gruesos."""
    x, y = posicion
    offset = 2 if (hasattr(fuente, 'size') and fuente.size >= 35) else 1
    # Dibujar la sombra en un tono oscuro que combine con el diseño premium
    draw.text((x + offset, y + offset), texto, font=fuente, fill='#0a0e17')
    # Dibujar el texto principal en primer plano
    draw.text((x, y), texto, font=fuente, fill=fill)

def wrap_text(text, font, max_width, draw):
    """Divide el texto en varias líneas si excede el ancho."""
    if not text or pd.isna(text): return ['']
    palabras = str(text).split(' ')
    lineas, actual = [], ''
    for palabra in palabras:
        prueba = f'{actual} {palabra}'.strip()
        ancho = draw.textbbox((0, 0), prueba, font=font)[2]
        if ancho <= max_width:
            actual = prueba
        else:
            if actual: lineas.append(actual)
            actual = palabra
    if actual: lineas.append(actual)
    return lineas

def generar_imagen_para_fila(tipo, datos, ruta_fondo, campos, titulo, subtitulo):
    """Renderiza la imagen con diseño Título-Contenido centrado y compacto."""
    raiz = obtener_ruta_raiz()
    if getattr(sys, 'frozen', False):
        # En producción compilada, guardar directamente en la carpeta images del Tótem
        ruta_carpeta_imagenes = os.path.join(raiz, 'compilado_totem', 'Casino_Totem', 'images')
    else:
        # En desarrollo con python
        ruta_carpeta_imagenes = os.path.join(raiz, 'images')
    
    if not os.path.exists(ruta_carpeta_imagenes):
        os.makedirs(ruta_carpeta_imagenes)

    # Carga y redimensiona el fondo
    img = Image.open(ruta_fondo).convert('RGBA') if os.path.exists(ruta_fondo) else Image.new('RGB', (1280, 720), (20, 30, 50))
    img = img.resize((1280, 720), Image.Resampling.LANCZOS)
    draw = ImageDraw.Draw(img)
    ancho_img, alto_img = img.size

    # --- AJUSTE DE FUENTES COMPACTAS ---
    try:
        f_tit = ImageFont.truetype('arialbd.ttf', 58) 
        f_sub = ImageFont.truetype('arialbd.ttf', 30) 
        f_txt = ImageFont.truetype('arial.ttf', 24)  # Fuente compacta para platos
    except:
        f_tit = f_sub = f_txt = ImageFont.load_default()

    # --- LAYOUT: TÍTULOS BAJADOS PARA LOGOS ---
    
    # Dibujar Título Principal (Respetando logos)
    x_tit = (ancho_img - draw.textbbox((0, 0), titulo, font=f_tit)[2]) / 2
    dibujar_texto_con_contorno(draw, (x_tit, 120), titulo, f_tit, '#FFD700')

    # Dibujar Subtítulo
    x_sub = (ancho_img - draw.textbbox((0, 0), subtitulo, font=f_sub)[2]) / 2
    dibujar_texto_con_contorno(draw, (x_sub, 180), subtitulo, f_sub, 'white')

    # --- NUEVO DISEÑO COMPACTO: TÍTULO SOBRE CONTENIDO (TODO CENTRADO) ---
    
    y_base = 240               # Comienzo del menú
    espacio_bloque = 85        # Espacio entre categorías completas
    interlineado_txt = 26      # Espacio entre líneas del plato
    # Ancho máximo para texto centrado (Márgenes anchos para limpieza)
    max_ancho_texto = ancho_img - 300 

    # Dibujar los bloques de comida
    for i, (campo, color) in enumerate(campos):
        
        # Coordenada Y actual del bloque
        y_actual = y_base + (i * espacio_bloque)

        # 1. DIBUJAR ETIQUETA (CENTRADA)
        etiqueta = campo.upper() + ':'
        x_et = (ancho_img - draw.textbbox((0, 0), etiqueta, font=f_sub)[2]) / 2
        dibujar_texto_con_contorno(draw, (x_et, y_actual), etiqueta, f_sub, 'white')

        # 2. DIBUJAR CONTENIDO (CENTRADO, JUSTO DEBAJO)
        contenido = datos.get(campo, 'No disponible')
        
        # Opcional: Puedes quitar la viñeta '• ' para un diseño aún más limpio si todo está centrado
        txt_para_dibujar = f'• {contenido}' 
        lineas = wrap_text(txt_para_dibujar, f_txt, max_ancho_texto, draw) 
        
        # Espacio pequeño entre Etiqueta y Plato (Compacto)
        y_linea = y_actual + 30 
        
        for linea in lineas:
            # Calculamos la X para centrar esta línea específica
            x_lin = (ancho_img - draw.textbbox((0, 0), linea, font=f_txt)[2]) / 2
            # Dibujamos CENTRADO
            dibujar_texto_con_contorno(draw, (x_lin, y_linea), linea, f_txt, color)
            y_linea += interlineado_txt 

    # Guardar archivo con nombre fijo en carpeta raíz/images
    nombre_archivo = f"minuta_{tipo}.png"
    ruta_final = os.path.join(ruta_carpeta_imagenes, nombre_archivo)
    
    # Convertir a RGB (PNG) y guardar en la carpeta de desarrollo
    img_rgb = img.convert('RGB')
    img_rgb.save(ruta_final, 'PNG')
    print(f'Imagen actualizada (Diseño Título-Contenido Centrado) en: {ruta_final}')
    
    # Copia automática realizada directamente en la ruta de destino (Paso 1)

def obtener_fecha_sistema_real():
    """Obtiene la fecha actual del sistema directamente del kernel de Windows, evitando caché de Python."""
    try:
        import ctypes
        class SYSTEMTIME(ctypes.Structure):
            _fields_ = [
                ("wYear", ctypes.c_ushort),
                ("wMonth", ctypes.c_ushort),
                ("wDayOfWeek", ctypes.c_ushort),
                ("wDay", ctypes.c_ushort),
                ("wHour", ctypes.c_ushort),
                ("wMinute", ctypes.c_ushort),
                ("wSecond", ctypes.c_ushort),
                ("wMilliseconds", ctypes.c_ushort)
            ]
        sys_time = SYSTEMTIME()
        ctypes.windll.kernel32.GetLocalTime(ctypes.byref(sys_time))
        return f"{sys_time.wYear}-{sys_time.wMonth:02d}-{sys_time.wDay:02d}"
    except Exception:
        return datetime.now().strftime('%Y-%m-%d')

def generar_imagenes(tipo):
    """Procesa la minuta buscando la fecha actual del sistema."""
    try:
        ruta_fondo, df, campos, titulo, subtitulo = cargar_minuta(tipo)
        hoy = obtener_fecha_sistema_real()
        fila_hoy = df[df['Fecha'] == hoy]

        if fila_hoy.empty:
            print(f"\n[AVISO {tipo.upper()}] No hay datos para hoy ({hoy}).")
            return

        for _, datos in fila_hoy.iterrows():
            generar_imagen_para_fila(tipo, datos, ruta_fondo, campos, titulo, subtitulo)
    except Exception as e:
        print(f"Error crítico en {tipo}: {e}")

if __name__ == '__main__':
    # Procesamos ambos tipos secuencialmente
    generar_imagenes('normal')
    generar_imagenes('sandwich')