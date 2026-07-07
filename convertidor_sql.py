# -*- coding: utf-8 -*-
"""
⚙️ TRADUCTOR / CONVERTIDOR AUTOMÁTICO DE SQL SERVER 2008 A POSTGRESQL

Este script lee un archivo de respaldo o script SQL generado por SQL Server (.sql)
y realiza reemplazos sintácticos mediante expresiones regulares para traducirlo
a un script compatible con PostgreSQL (.sql).

Uso:
  1. Copia tu archivo de base de datos antiguo (por ejemplo, 'respaldo.sql') en la raíz de este proyecto.
  2. Ejecuta este script desde la consola:
     venv\Scripts\python.exe convertidor_sql.py
  3. El script generará un archivo llamado 'respaldo_postgresql.sql' compatible con pgAdmin.
"""

import os
import re
import sys

def traducir_sql(ruta_entrada, ruta_salida):
    if not os.path.exists(ruta_entrada):
        print(f"\n❌ Error: No se encontró el archivo '{ruta_entrada}' en la raíz del proyecto.")
        print("Asegúrate de copiar el archivo .sql que te dio tu jefe en esta misma carpeta.\n")
        return False

    print(f"📖 Leyendo archivo '{ruta_entrada}'...")
    try:
        # 1. Leer los primeros bytes en crudo para detectar codificación
        with open(ruta_entrada, 'rb') as f_bin:
            primeros_bytes = f_bin.read(4)
        
        # SQL Server suele exportar en UTF-16 LE (Little Endian), lo que genera bytes nulos alternados
        if primeros_bytes.startswith(b'\xff\xfe') or primeros_bytes.startswith(b'\xfe\xff') or b'\x00' in primeros_bytes:
            codificacion = 'utf-16'
        else:
            codificacion = 'utf-8-sig' # UTF-8 con o sin BOM
            
        print(f"🔍 Codificación detectada: {codificacion}")
        with open(ruta_entrada, 'r', encoding=codificacion) as f:
            contenido = f.read()
            
    except UnicodeDecodeError:
        # Fallback a latin-1 si el parser UTF-8/UTF-16 llegara a fallar
        try:
            print("⚠️ Reintentando lectura con codificación 'latin-1'...")
            with open(ruta_entrada, 'r', encoding='latin-1') as f:
                contenido = f.read()
        except Exception as e:
            print(f"❌ Error crítico al leer el archivo: {e}")
            return False
    except Exception as e:
        print(f"❌ Error al leer el archivo: {e}")
        return False

    print("⚡ Traduciendo sintaxis SQL Server (T-SQL) a PostgreSQL...")

    # Detectar el nombre de la base de datos original si existe en la sentencia USE (por ejemplo, 'vales' o 'Vales')
    match_db = re.search(r'(?i)^\s*USE\s+\[?(\w+)\]?', contenido, flags=re.MULTILINE)
    nombre_bd = match_db.group(1).lower() if match_db else "vales"

    # 0. Eliminar los inserts de la tabla de transacciones 'tiene' (historial de vales)
    # según requerimiento de TI para arrancar de cero, pero CONSERVANDO los registros de la tabla
    # 'autorizacion' que son necesarios para validar permisos de impresión.
    print("🧹 Eliminando datos históricos de vales de la tabla 'tiene' (arranque desde cero)...")
    contenido = re.sub(r'(?im)^\s*INSERT\s+(?:INTO\s+)?\[?(?:dbo)?\]?\.?\[?tiene\]?\b.*$', '', contenido)

    # 1. Eliminar sentencias específicas de control de SQL Server (GO, USE, SET, PRINT, etc.)
    contenido = re.sub(r'(?i)^\s*USE\s+\[?\w+\]?.*;?', '', contenido, flags=re.MULTILINE)
    contenido = re.sub(r'(?i)^\s*GO\b.*;?', '', contenido, flags=re.MULTILINE)
    contenido = re.sub(r'(?i)^\s*SET\s+\w+\s+\w+.*;?', '', contenido, flags=re.MULTILINE)
    contenido = re.sub(r'(?i)^\s*SET\s+IDENTITY_INSERT\s+\[?\w+\]?\.?\[?\w+\]?\s+(ON|OFF).*;?', '', contenido, flags=re.MULTILINE)
    
    # Comentar las sentencias PRINT de SQL Server para que no rompan la sintaxis en PostgreSQL
    contenido = re.sub(r'(?im)^\s*print\s+(.*)$', r'-- PRINT \1', contenido)    # Eliminar llamadas a procedimientos almacenados de sistema de SQL Server (como sp_addextendedproperty), 
    # incluyendo bloques multilínea complejos (como los diagramas de base de datos que contienen 'Begin DesignProperties')
    contenido = re.sub(
        r'(?is)\bEXEC\s+(?:sys\.)?sp_addextendedproperty\b.*?(?=\r?\n\s*(?:CREATE|INSERT|ALTER|SET|GO|USE|EXEC|\-\-|\/\*|$))',
        '',
        contenido
    )    
    # 2. Reemplazar prefijos de esquema y corchetes de tablas/columnas
    # Ej: [dbo].[TRABAJADOR] -> trabajador
    contenido = re.sub(r'\[dbo\]\.', '', contenido, flags=re.IGNORECASE)
    # Remover prefijos de esquema dbo. sueltos (sin corchetes)
    contenido = re.sub(r'\bdbo\.', '', contenido, flags=re.IGNORECASE)
    # Remover corchetes de palabras individuales: [rut] -> rut
    contenido = re.sub(r'\[(\w+)\]', r'\1', contenido)

    # 3. Remover prefijos N de strings nacionales (Unicode en SQL Server): N'Juan' -> 'Juan'
    contenido = re.sub(r"\bN'((?:''|[^'])*)'", r"'\1'", contenido)

    # 3.5. Normalizar la capitalización del Dígito Verificador (DV) 'k' en los RUTs
    # SQL Server es case-insensitive por defecto (trata 'k' y 'K' igual), pero PostgreSQL 
    # es case-sensitive. Si un trabajador se inserta con '12345678-k' y en otra tabla 
    # se busca como '12345678-K', PostgreSQL arrojará un error de violación de llave foránea.
    # Esta regla convierte todos los RUTs que terminan en 'k' (minúscula) a 'K' (mayúscula).
    print("🔤 Normalizando capitalización de RUTs (k minúscula a K mayúscula)...")
    contenido = re.sub(
        r"('\d+(?:\.\d{3})*-)k(')",
        lambda m: m.group(1) + "K" + m.group(2),
        contenido
    )

    # 4. Traducir tipos de datos del sistema en CREATE TABLE
    reemplazos_tipos = [
        (r'(?i)\bNVARCHAR\s*\(', 'VARCHAR('),
        (r'(?i)\bNTEXT\b', 'TEXT'),
        (r'(?i)\bDATETIME\b', 'TIMESTAMP'),
        (r'(?i)\bDATETIME2\b', 'TIMESTAMP'),
        (r'(?i)\bBIT\b', 'INTEGER'), # Nuestro modelo usa Integer para estados (0 y 1)
        (r'(?i)\bINT\s+IDENTITY\s*\(\s*\d+\s*,\s*\d+\s*\)', 'SERIAL'),
        (r'(?i)\bINT\s+IDENTITY\b', 'SERIAL'),
        (r'(?i)\bIMAGE\b', 'BYTEA'),
        (r'(?i)\bMONEY\b', 'NUMERIC(19,4)'),
    ]

    for patron, reemplazo in reemplazos_tipos:
        contenido = re.sub(patron, reemplazo, contenido)

    # 4.5. Remover sentencias de índices y constraints exclusivas de SQL Server
    # Remover palabras CLUSTERED y NONCLUSTERED (ERROR: syntax error at or near "CLUSTERED")
    contenido = re.sub(r'(?i)\b(NON)?CLUSTERED\b', '', contenido)
    
    # Remover bloques WITH (...) de configuración de índices de SQL Server (ej: WITH (PAD_INDEX = OFF, ...))
    contenido = re.sub(r'(?i)\bWITH\s*\(\s*PAD_INDEX\s*=[^)]*\)', '', contenido)
    
    # Remover destinaciones físicas ON [PRIMARY] o ON PRIMARY
    contenido = re.sub(r'(?i)\bON\s+\[?PRIMARY\]?(?!\w)', '', contenido)
    
    # Remover destinaciones de almacenamiento de objetos grandes TEXTIMAGE_ON [PRIMARY] o TEXTIMAGE_ON PRIMARY
    contenido = re.sub(r'(?i)\bTEXTIMAGE_ON\s+\[?PRIMARY\]?(?!\w)', '', contenido)
    
    # Remover ASC/DESC dentro de paréntesis de restricciones de SQL Server: (rut ASC, codigo_a ASC) -> (rut, codigo_a)
    contenido = re.sub(r'(?i)\s+\b(ASC|DESC)\b\s*(?=\s*[,\)])', '', contenido)

    # Eliminar posibles comas huérfanas previas al cierre de paréntesis causadas por otras limpiezas
    contenido = re.sub(r'\s*,\s*\)', ')', contenido)
    
    # Adaptar sintaxis ALTER TABLE de SQL Server para llaves foráneas (WITH CHECK ADD -> ADD)
    contenido = re.sub(r'(?i)\bWITH\s+(?:NO)?CHECK\s+ADD\b', 'ADD', contenido)
    
    # Eliminar sentencias inútiles de habilitación de constraints de SQL Server (CHECK CONSTRAINT)
    contenido = re.sub(r'(?im)^\s*ALTER\s+TABLE\s+[\w"]+\s+CHECK\s+CONSTRAINT\s+[\w"]+.*;?', '', contenido)

    # 5. Adaptar booleanos / bits de SQL Server a PostgreSQL
    # SQL Server usa 1 y 0 para bit. Si la tabla destino usa BOOLEAN en PostgreSQL,
    # reemplazamos bits en inserts, pero como el modelo usa Integer para "estado" (1 y 0),
    # no requerimos cambiar 1 y 0 a true/false para esa columna específica.

    # 6. Adaptar nombres de tablas en INSERT a minúsculas
    # pgAdmin prefiere nombres de tablas en minúsculas. 
    # Ej: INSERT INTO TRABAJADOR ... -> INSERT INTO trabajador ...
    def minusculizar_tabla(match):
        return f"INSERT INTO {match.group(1).lower()}"
    
    contenido = re.sub(r'(?i)INSERT\s+INTO\s+(\w+)', minusculizar_tabla, contenido)
    contenido = re.sub(r'(?i)INSERT\s+(\w+)', lambda m: f"INSERT INTO {m.group(1).lower()}", contenido)

    # 6.5. Asegurar puntos y comas (semicolons) al final de CREATE TABLE e INSERT INTO
    # PostgreSQL requiere que cada sentencia termine estrictamente con punto y coma (;).
    # SQL Server no las genera por defecto, lo que causa errores en lotes (batches).
    
    # Agregar punto y coma a la línea de cierre de las tablas (paréntesis solo en la línea)
    contenido = re.sub(r'(?im)^\s*\)\s*$', ');', contenido)
    
    # Agregar punto y coma al final de cada línea de inserción (INSERT INTO)
    contenido = re.sub(r'(?im)^(\s*INSERT\s+INTO\s+.*?);?\s*$', r'\1;', contenido)

    # Agregar punto y coma a las líneas que cierran restricciones FOREIGN KEY (ej. REFERENCES...)
    contenido = re.sub(r'(?im)^(\s*REFERENCES\s+[\w"]+\s*\([^)]*\))\s*$', r'\1;', contenido)
    
    # Agregar punto y coma a sentencias multilínea anteriores (como CREATE VIEW) que terminan justo antes de un comentario de objeto
    contenido = re.sub(r'(?im)(?<=[\w\)])\s*(\r?\n\s*/\*\*\*\*\*\*)', r';\1', contenido)

    # 7. Traducir funciones de conversión de fecha SQL Server a PostgreSQL (CONVERT(TIMESTAMP, '...', 102))
    contenido = re.sub(r'(?i)\bCONVERT\s*\(\s*TIMESTAMP\s*,\s*(\'[^\\\']*\')\s*,\s*\d+\s*\)', r'\1::TIMESTAMP', contenido)
    
    # Convertir llamadas a fechas raras de SQL Server si las hubiera (ej: CAST(0x... AS DateTime))
    # Generalmente SQL Server exporta fechas como strings normales: '2026-05-28 12:00:00' que son compatibles.

    # Cabecera con instrucción CREATE DATABASE
    cabecera = f"""-- ====================================================================
-- SCRIPT MIGRADO AUTOMÁTICAMENTE DE SQL SERVER 2008 A POSTGRESQL
-- ====================================================================
-- IMPORTANTE: Para que las tablas se creen correctamente, ejecuta primero
-- la siguiente línea en pgAdmin para crear la base de datos física:
--
-- CREATE DATABASE {nombre_bd};
--
-- Una vez creada, conéctate a la base de datos '{nombre_bd}' y ejecuta el resto
-- de este script.
-- ====================================================================

"""
    contenido = cabecera + contenido

    # Guardar resultado
    print(f"💾 Guardando archivo traducido en '{ruta_salida}'...")
    try:
        with open(ruta_salida, 'w', encoding='utf-8') as f:
            f.write(contenido)
        print("\n🎉 ¡Traducción completada con éxito!")
        print(f"📍 El archivo resultante está listo en: {os.path.abspath(ruta_salida)}")
        print("👉 Puedes abrir pgAdmin 4, abrir la herramienta Query Tool en tu base de datos 'casino_salmones' y ejecutar este archivo.")
        return True
    except Exception as e:
        print(f"❌ Error al guardar el archivo de salida: {e}")
        return False

if __name__ == "__main__":
    # Nombre por defecto del archivo de entrada
    nombre_entrada = "respaldo.sql"
    nombre_salida = "respaldo_postgresql.sql"

    # Permitir pasar el nombre del archivo como argumento
    if len(sys.argv) > 1:
        nombre_entrada = sys.argv[1]
        
    if len(sys.argv) > 2:
        nombre_salida = sys.argv[2]

    print("====================================================")
    print("  TRADUCTOR DE SQL SERVER 2008 A POSTGRESQL  ")
    print("====================================================")
    
    exito = traducir_sql(nombre_entrada, nombre_salida)
    if not exito:
        print("\n💡 Instrucciones:")
        print(f"1. Consigue el archivo de tu jefe (ej. 'minuta_bd.sql')")
        print(f"2. Cópialo en esta carpeta y cámbiale el nombre a '{nombre_entrada}'")
        print(f"3. O ejecuta:")
        print(f"   venv\\Scripts\\python.exe convertidor_sql.py tu_archivo.sql")
        print("====================================================\n")
