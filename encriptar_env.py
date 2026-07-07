# -*- coding: utf-8 -*-
"""
HERRAMIENTA DE SOPORTE DE TI - CASINO SALMONES ANTÁRTICA

Esta herramienta permite cifrar y descifrar de forma transparente los archivos de configuración (.env).
Soporta dos modos de operación:
1. Modo Doble Clic (Automático): Detecta el estado del archivo y alterna (Cifra o Descifra y abre el Notepad).
2. Modo Consola (Parámetros): Para uso avanzado de scripts y automatizaciones.
"""
import os
import sys
import subprocess
import ctypes

# Asegurar ruta raíz del proyecto
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from config.crypto import cifrar_descifrar
except ImportError:
    # Si se ejecuta fuera del entorno de desarrollo original
    import hashlib
    MASTER_KEY = "sasa_123"
    def cifrar_descifrar(data: bytes, key: str = MASTER_KEY) -> bytes:
        key_hash = hashlib.sha256(key.encode('utf-8')).digest()
        result = bytearray()
        block_index = 0
        for i, b in enumerate(data):
            if i % 32 == 0:
                keystream = hashlib.sha256(key_hash + block_index.to_bytes(4, 'big')).digest()
                block_index += 1
            result.append(b ^ keystream[i % 32])
        return bytes(result)

ENV_PATH = ".env"
ENC_ENV_PATH = ".env.enc"

TEMPLATE_ENV = """DB_HOST=100.124.105.74
DB_PORT=5432
DB_USER=postgres
DB_PASSWORD=Linux1234
DB_NAME=vales
SQLALCHEMY_ECHO=False
DEBUG=True
# IMPRESORA_TICKET=DEFAULT
"""

def msg_box(titulo, mensaje, es_error=False):
    """Muestra una ventana emergente nativa de Windows sin dependencias de PyQt."""
    tipo = 0x10 if es_error else 0x40  # 0x10: MB_ICONERROR, 0x40: MB_ICONINFORMATION
    ctypes.windll.user32.MessageBoxW(0, mensaje, titulo, tipo)

def ejecutar_doble_clic():
    # Caso 1: Existe el archivo plano .env -> Cifrarlo y protegerlo
    if os.path.exists(ENV_PATH):
        try:
            with open(ENV_PATH, 'r', encoding='utf-8') as f:
                datos_planos = f.read()
            
            datos_cifrados = cifrar_descifrar(datos_planos.encode('utf-8'))
            with open(ENC_ENV_PATH, 'wb') as f_enc:
                f_enc.write(datos_cifrados)
                
            os.remove(ENV_PATH)
            msg_box(
                "Casino Salmones - Seguridad TI",
                "¡Éxito!\nEl archivo de configuración (.env) ha sido cifrado de forma segura en (.env.enc).\n\n"
                "El archivo original en texto plano ha sido eliminado para protección del sistema."
            )
        except Exception as e:
            msg_box("Error", f"No se pudo cifrar el archivo de configuración: {e}", es_error=True)
            
    # Caso 2: No existe .env pero sí .env.enc -> Descifrar y abrir para edición
    elif os.path.exists(ENC_ENV_PATH):
        try:
            with open(ENC_ENV_PATH, 'rb') as f_enc:
                datos_cifrados = f_enc.read()
                
            datos_planos = cifrar_descifrar(datos_cifrados).decode('utf-8')
            with open(ENV_PATH, 'w', encoding='utf-8') as f:
                f.write(datos_planos)
            
            # Abrir Notepad automáticamente
            subprocess.Popen(["notepad.exe", ENV_PATH])
            
            msg_box(
                "Casino Salmones - Configuración Abierta",
                "Se ha descifrado el archivo y abierto con el Bloc de notas.\n\n"
                "1. Realice los cambios necesarios en el archivo de texto.\n"
                "2. Guarde y cierre el Bloc de notas.\n"
                "3. Vuelva a hacer DOBLE CLIC en este programa para cifrar y proteger la configuración."
            )
        except Exception as e:
            msg_box("Error", f"No se pudo descifrar la configuración: {e}", es_error=True)
            
    # Caso 3: No existe ninguno -> Crear plantilla
    else:
        try:
            with open(ENV_PATH, 'w', encoding='utf-8') as f:
                f.write(TEMPLATE_ENV)
            
            subprocess.Popen(["notepad.exe", ENV_PATH])
            
            msg_box(
                "Casino Salmones - Plantilla Creada",
                "No se encontró ningún archivo de configuración previo.\n\n"
                "Se ha creado una plantilla limpia (.env) y abierto con el Bloc de notas.\n"
                "Edite los campos, guarde y vuelva a hacer DOBLE CLIC para cifrarla."
            )
        except Exception as e:
            msg_box("Error", f"No se pudo crear la plantilla: {e}", es_error=True)

def ejecutar_consola(accion):
    if accion == "--encrypt":
        if not os.path.exists(ENV_PATH):
            print(f"[ERROR] No existe el archivo plano '{ENV_PATH}' para cifrar.")
            sys.exit(1)
        try:
            with open(ENV_PATH, 'r', encoding='utf-8') as f:
                datos_planos = f.read()
            datos_cifrados = cifrar_descifrar(datos_planos.encode('utf-8'))
            with open(ENC_ENV_PATH, 'wb') as f_enc:
                f_enc.write(datos_cifrados)
            os.remove(ENV_PATH)
            print(f"[ÉXITO] Cifrado completado. Generado: {ENC_ENV_PATH}")
        except Exception as e:
            print(f"[ERROR] Falló el cifrado: {e}")
            sys.exit(1)
            
    elif accion == "--decrypt":
        if not os.path.exists(ENC_ENV_PATH):
            print(f"[ERROR] No existe el archivo cifrado '{ENC_ENV_PATH}' para descifrar.")
            sys.exit(1)
        try:
            with open(ENC_ENV_PATH, 'rb') as f_enc:
                datos_cifrados = f_enc.read()
            datos_planos = cifrar_descifrar(datos_cifrados).decode('utf-8')
            with open(ENV_PATH, 'w', encoding='utf-8') as f:
                f.write(datos_planos)
            print(f"[ÉXITO] Descifrado completado. Generado: {ENV_PATH}")
        except Exception as e:
            print(f"[ERROR] Falló el descifrado: {e}")
            sys.exit(1)

def main():
    # Si se ejecuta pasándole argumentos (Modo consola)
    if len(sys.argv) > 1:
        if sys.argv[1] not in ["--encrypt", "--decrypt"]:
            print("Uso: python encriptar_env.py [--encrypt | --decrypt]")
            sys.exit(1)
        ejecutar_consola(sys.argv[1])
    # Si se ejecuta sin argumentos (Doble clic / Modo ventana)
    else:
        ejecutar_doble_clic()

if __name__ == "__main__":
    main()
