# -*- coding: utf-8 -*-
"""
Módulo de Utilidades Compartidas del Sistema (Casino & SAP).

Provee rutinas críticas transversales que incluyen la configuración unificada de logs,
la validación e impresión formateada del Rol Único Tributario (R.U.T. Chileno) mediante 
el algoritmo matemático del Módulo 11, y la integración directa a nivel de sistema operativo
con impresoras térmicas de tickets (POS) a través de comandos crudos (RAW).
"""
import os
import logging
from config.settings import LOG_FILE

# --- CONFIGURACIÓN DE LOGGING CENTRALIZADO ---
# Define la salida dual: escribe en el archivo físico rotativo de auditoría y 
# de forma simultánea en la consola estándar de Windows (StreamHandler).
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)

def get_logger(name: str):
    """
    Obtiene o crea una instancia de logger configurada con el nombre del módulo solicitante.
    
    Uso:
        logger = get_logger(__name__)
    """
    return logging.getLogger(name)

def validar_rut_chileno(rut: str) -> bool:
    """
    Valida la veracidad matemática de un RUT Chileno.
    
    Soporta formatos flexibles: '12.345.678-9', '12345678-9', o '123456789'.
    
    Algoritmo del Módulo 11 Chileno:
        1. Elimina caracteres no alfanuméricos (puntos, guiones, espacios) y convierte a mayúsculas.
        2. Extrae la serie numérica y el Dígito Verificador (DV) final.
        3. Realiza la sumatoria de los dígitos numéricos invertidos multiplicándolos secuencialmente 
           por factores desde el 2 hasta el 7 (reiniciando al llegar al 8).
        4. Calcula el residuo de la sumatoria dividido por 11 (resto = suma % 11).
        5. Determina el valor esperado del DV:
           - Si 11 - resto == 11, el DV es '0'.
           - Si 11 - resto == 10, el DV es 'K'.
           - En cualquier otro caso, es el residuo convertido en string.
        6. Retorna True si el DV calculado coincide con el DV provisto en el input.
    """
    # Sanitizar el string eliminando marcas visuales comunes
    rut_limpio = rut.replace(".", "").replace("-", "").replace(" ", "").upper()
    
    # Verificar que el rango de caracteres sea consistente para la población de Chile
    if len(rut_limpio) < 8 or len(rut_limpio) > 9:
        return False
    
    try:
        # Separar el cuerpo numérico del Dígito Verificador (último caracter)
        num_parte_str = rut_limpio[:-1]
        verificador = rut_limpio[-1]
        
        # Validar que no contenga letras en la porción del cuerpo numérico
        int(num_parte_str)
        
        # Bucle del algoritmo ponderador Modulo 11
        suma = 0
        multiplicador = 2
        for d in reversed(num_parte_str):
            suma += int(d) * multiplicador
            multiplicador += 1
            if multiplicador > 7:
                multiplicador = 2
                
        resto = suma % 11
        digito_calculado = 11 - resto
        
        # Mapear los valores de frontera especiales (10 y 11)
        if digito_calculado == 11:
            digito_esperado = '0'
        elif digito_calculado == 10:
            digito_esperado = 'K'
        else:
            digito_esperado = str(digito_calculado)
            
        return verificador == digito_esperado
        
    except ValueError:
        # Falla si contiene caracteres inválidos
        return False

def formatear_rut_chileno(rut: str) -> str:
    """
    Normaliza y formatea un string crudo de RUT a su nomenclatura chilena estándar: 12.345.678-9.
    """
    rut_limpio = rut.replace(".", "").replace("-", "").replace(" ", "").upper()
    
    if len(rut_limpio) < 8:
        return rut
    
    # Extraer el Dígito Verificador (última posición)
    if len(rut_limpio) == 8:
        num_parte = rut_limpio[:7]
        verificador = rut_limpio[7]
    else:
        num_parte = rut_limpio[:8]
        verificador = rut_limpio[8]
    
    # Formatear la parte numérica agregando separadores de miles
    num_formateado = f"{int(num_parte):,}".replace(",", ".")
    
    return f"{num_formateado}-{verificador}"

def enviar_a_impresora_fisica(nombre_impresora: str, texto: str) -> bool:
    """
    Envía un flujo de texto RAW de bajo nivel directamente al spooler de la impresora en Windows.
    
    Es de vital importancia para el hardware de ticket POS (térmicas), ya que evita renderizar
    pantallas gráficas lentas, permitiendo cortes automáticos de papel rápidos y control de caracteres nativo.
    
    Detalles Técnicos:
        - Si el nombre de la impresora se define como 'DEFAULT' o vacío, utiliza la predeterminada por Windows.
        - Codifica en 'cp850' (página de códigos OEM latinoamericana) para asegurar que tildes,
          ñ, Ñ y signos de pesos se impriman perfectamente en los cabezales POS Epson/3nStar.
        - Utiliza la API nativa de win32print (OpenPrinter, StartDocPrinter, WritePrinter) para saltear
          los drivers de renderizado estándar.
    """
    try:
        import win32print
        
        # Recupera la impresora por defecto si no se definió una específica
        if nombre_impresora.upper() == "DEFAULT" or not nombre_impresora:
            nombre_impresora = win32print.GetDefaultPrinter()
            
        hPrinter = win32print.OpenPrinter(nombre_impresora)
        try:
            # Abre el documento en modo RAW directo
            hJob = win32print.StartDocPrinter(hPrinter, 1, ("Vale de Consumo", None, "RAW"))
            try:
                win32print.StartPagePrinter(hPrinter)
                # Codificar a cp850 para impresoras térmicas
                win32print.WritePrinter(hPrinter, texto.encode('cp850'))
                win32print.EndPagePrinter(hPrinter)
            finally:
                win32print.EndDocPrinter(hPrinter)
        finally:
            win32print.ClosePrinter(hPrinter)
        return True
    except Exception as e:
        print(f"\n   [Impresora Fisica] Error al enviar impresion a '{nombre_impresora}': {e}\n")
        return False

