import pandas as pd
from docx import Document
import os
import glob
from datetime import datetime, timedelta

def buscar_archivo_sandwich():
    # Buscamos específicamente archivos que empiecen con 'MINUTA' en la subcarpeta
    ruta_busqueda = os.path.join("genMenuSandwich", "MINUTA*.docx")
    archivos = glob.glob(ruta_busqueda)
    if not archivos:
        return None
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
        from datetime import datetime
        return datetime(sys_time.wYear, sys_time.wMonth, sys_time.wDay, sys_time.wHour, sys_time.wMinute, sys_time.wSecond)
    except Exception:
        return datetime.now()

def parsear_minuta_sandwich(ruta_docx):
    doc = Document(ruta_docx)
    dias_busqueda = {
        "LUNES": "LUNES", "MARTES": "MARTES", "MIERCOLES": "MIERCOLES", 
        "MIÉRCOLES": "MIERCOLES", "JUEVES": "JUEVES", "VIERNES": "VIERNES", 
        "SABADO": "SABADO", "SÁBADO": "SABADO", "DOMINGO": "DOMINGO"
    }
    
    menu_datos = {}
    dia_actual = None
    lineas_acumuladas = []

    for para in doc.paragraphs:
        texto = para.text.strip().upper()
        if not texto: continue

        es_dia = False
        for d_key, d_val in dias_busqueda.items():
            if texto.startswith(d_key):
                if dia_actual and lineas_acumuladas:
                    menu_datos[dia_actual] = lineas_acumuladas
                
                dia_actual = d_val
                lineas_acumuladas = []
                es_dia = True
                break
        
        if not es_dia and dia_actual:
            palabras_filtro = ["CALS", "FECHA", "SALMONES", "SÁNDWICH", "HORA", "PROT"]
            if all(x not in texto for x in palabras_filtro):
                lineas_acumuladas.append(para.text.strip())

    if dia_actual and lineas_acumuladas:
        menu_datos[dia_actual] = lineas_acumuladas

    # --- Configuración de Fechas Automática ---
    hoy = obtener_fecha_sistema_real()

    dias_al_lunes = hoy.weekday() 
    fecha_base = hoy - timedelta(days=dias_al_lunes)
    
    datos_finales = []
    lista_dias = ["LUNES", "MARTES", "MIERCOLES", "JUEVES", "VIERNES", "SABADO", "DOMINGO"]
    
    for i, d in enumerate(lista_dias):
        fecha_fila = (fecha_base + timedelta(days=i)).strftime("%Y-%m-%d")
        opciones = menu_datos.get(d, [])
        
        # Cambio de nombres de columnas solicitado
        datos_finales.append({
            "Fecha": fecha_fila,
            "Dia": d.capitalize(),
            "Sandwich 1": opciones[0] if len(opciones) > 0 else "No disponible",
            "Sandwich 2": opciones[1] if len(opciones) > 1 else "No disponible",
            "Acompanamiento": opciones[2] if len(opciones) > 2 else "Bebida y Fruta"
        })

    return datos_finales

def ejecutar():
    archivo_encontrado = buscar_archivo_sandwich()
    
    if not archivo_encontrado:
        print("Error: No se encontró ningún archivo en 'genMenuSandwich'.")
        return

    print(f"Procesando: {archivo_encontrado}...")
    
    try:
        os.makedirs("GenImagen", exist_ok=True)
        
        resultados = parsear_minuta_sandwich(archivo_encontrado)
        df = pd.DataFrame(resultados)
        
        # Guardamos el Excel en GenImagen con los nuevos encabezados
        ruta_salida = os.path.join("GenImagen", "minuta_sandwich.xlsx")
        df.to_excel(ruta_salida, index=False)
        print(f"¡Éxito! Archivo generado en: {ruta_salida}")
        
    except PermissionError:
        print(f"Error: El archivo Excel en 'GenImagen' está abierto.")
    except Exception as e:
        print(f"Error inesperado: {e}")

if __name__ == "__main__":
    ejecutar()