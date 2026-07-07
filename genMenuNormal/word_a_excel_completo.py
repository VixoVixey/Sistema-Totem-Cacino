import pandas as pd
from docx import Document
import os
import glob
from datetime import datetime, timedelta

def buscar_archivo_minuta():
    # Buscamos dentro de la subcarpeta específica donde dejas el Word
    ruta_busqueda = os.path.join("genMenuNormal", "MINUTAS*.docx")
    archivos = glob.glob(ruta_busqueda)
    if not archivos:
        return None
    # Retorna el archivo más reciente por fecha de modificación
    return max(archivos, key=os.path.getmtime)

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
        return datetime(sys_time.wYear, sys_time.wMonth, sys_time.wDay, sys_time.wHour, sys_time.wMinute, sys_time.wSecond)
    except Exception:
        return datetime.now()

def parsear_minuta_total(ruta_docx):
    doc = Document(ruta_docx)
    # Variantes para no saltar días con tildes
    dias_busqueda = {
        "LUNES": "LUNES", "MARTES": "MARTES", "MIERCOLES": "MIERCOLES", 
        "MIÉRCOLES": "MIERCOLES", "JUEVES": "JUEVES", "VIERNES": "VIERNES", 
        "SABADO": "SABADO", "SÁBADO": "SABADO", "DOMINGO": "DOMINGO"
    }
    
    menu_normal = {}
    menu_hipo = {}
    seccion_actual = None 
    dia_actual = None
    lineas_acumuladas = []

    for para in doc.paragraphs:
        texto = para.text.strip().upper()
        if not texto: continue

        # Filtro de Secciones
        if "MINUTA NORMAL" in texto:
            seccion_actual = "NORMAL"
            continue
        elif "MINUTA HIPOCALORICA" in texto:
            if dia_actual and lineas_acumuladas:
                menu_normal[dia_actual] = lineas_acumuladas
            seccion_actual = "HIPO"
            dia_actual = None
            lineas_acumuladas = []
            continue

        es_dia = False
        for d_key, d_val in dias_busqueda.items():
            if texto.startswith(d_key):
                if dia_actual and lineas_acumuladas:
                    if seccion_actual == "NORMAL": menu_normal[dia_actual] = lineas_acumuladas
                    else: menu_hipo[dia_actual] = lineas_acumuladas
                
                dia_actual = d_val
                lineas_acumuladas = []
                es_dia = True
                break
        
        if not es_dia and dia_actual and seccion_actual:
            # Filtro para ignorar la observación "CADA MINUTA..." y otros datos basura
            palabras_basura = ["CALS", "FECHA", "OBSERVACIONES", "CADA MINUTA", "PAN DE 100"]
            if all(x not in texto for x in palabras_basura):
                lineas_acumuladas.append(para.text.strip())

    if dia_actual and lineas_acumuladas:
        if seccion_actual == "NORMAL": menu_normal[dia_actual] = lineas_acumuladas
        else: menu_hipo[dia_actual] = lineas_acumuladas

    # --- Configuración de Fechas Automática ---
    hoy = obtener_fecha_sistema_real()

    dias_al_lunes = hoy.weekday() 
    fecha_base = hoy - timedelta(days=dias_al_lunes)
    
    datos_finales = []
    lista_dias = ["LUNES", "MARTES", "MIERCOLES", "JUEVES", "VIERNES", "SABADO", "DOMINGO"]
    
    for i, d in enumerate(lista_dias):
        fecha_actual = (fecha_base + timedelta(days=i)).strftime("%Y-%m-%d")
        platos_n = menu_normal.get(d, [])
        platos_h = menu_hipo.get(d, ["No disponible"])
        
        datos_finales.append({
            "Fecha": fecha_actual, 
            "Dia": d.capitalize(),
            "Principal": f"{platos_n[0]} / {platos_n[1]}" if len(platos_n) >= 2 else (platos_n[0] if platos_n else "Ver Word"),
            "Alternativo": next((l for l in platos_n if "ALT" in l.upper()), "N/A").replace("Alt y Noche:", "").strip(),
            "Hipocalorica": " / ".join(platos_h[:2]) if len(platos_h) >= 2 else platos_h[0],
            "Acompanamiento": "Ensalada Surtida",
            "Postre/Jugo": next((l for l in platos_n if any(p in l.upper() for p in ["FRUTA", "FLAN", "JALEA"])), "Jugo/Fruta")
        })

    return datos_finales

def ejecutar():
    archivo = buscar_archivo_minuta()
    if not archivo:
        print("Error: No se encontró el archivo de Word (MINUTAS...) en la carpeta 'genMenuNormal'")
        return

    try:
        # Aseguramos que la carpeta de destino exista
        os.makedirs("GenImagen", exist_ok=True)
        
        df = pd.DataFrame(parsear_minuta_total(archivo))
        
        # --- CAMBIO DE RUTA DE SALIDA ---
        nombre_excel = os.path.join("GenImagen", "minuta_normal.xlsx")
        df.to_excel(nombre_excel, index=False)
        print(f"¡Éxito! Se ha actualizado '{nombre_excel}' con la minuta normal.")
        
    except PermissionError:
        print(f"Error: Cierra el archivo '{nombre_excel}' antes de ejecutar el script.")
    except Exception as e:
        print(f"Error inesperado: {e}")

if __name__ == "__main__":
    ejecutar()