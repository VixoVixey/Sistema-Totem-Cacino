# 🎰 Sistema de Vales de Casino e Imputación Contable SAP

Una solución integral, robusta y segura diseñada para la gestión de vales de casino e integración contable SAP en entornos corporativos (desarrollada para *Salmones Antártica S.A.*).

El sistema reemplaza una arquitectura legacy en C# .NET por una suite modular moderna construida en **Python 3.10+ (PyQt6)**, utilizando el patrón **Repository** y persistencia relacional con **PostgreSQL / SQLAlchemy**.

---

## 🚀 Módulos del Sistema

La solución está dividida en cuatro aplicaciones independientes que comparten una base de datos centralizada:

1. **Tótem de Autoservicio (`main.py`)**:
   * Interfaz táctil a pantalla completa orientada a los trabajadores.
   * Valida RUTs chilenos mediante el algoritmo oficial del **Módulo 11**.
   * Sistema de confirmación táctil "¿Eres tú?" para evitar errores de digitación.
   * Mecanismo de **Autoprotección y Rollback**: si la ticketera física falla (falta de papel, desconexión), la transacción en la base de datos se deshace automáticamente para evitar bloquear al trabajador.
2. **Panel de Administración (`main_admin.py`)**:
   * Administrador premium con control de accesos.
   * Gestión completa (CRUD) de trabajadores, áreas operativas (con parámetros SAP) y tipos de colación.
3. **Monitor de Cocina (`main_cocina.py`)**:
   * Panel rápido optimizado para el personal del casino.
   * Permite buscar trabajadores en tiempo real y visualizar de forma gráfica (badges semánticos) si ya retiraron su colación del día.
4. **Reportador Contable SAP (`main_reportes.py`)**:
   * Módulo financiero para auditoría.
   * Consolida y exporta planillas formateadas en **Excel (xlsx)** a través de `openpyxl`, estructuradas con los códigos contables de SAP (Cuenta Libro Mayor, Centro de Costo, CEBE y Clave de Movimiento `CLV.MOV=40`) listas para su imputación directa.

---

## 🔒 Características de Seguridad y Robustez

* **Cifrado de Variables al Vuelo (`encriptar_env.py`)**:
  * Utilidad de TI para cifrar y proteger el archivo `.env` en un archivo binario `.env.enc` mediante un cifrador de flujo XOR simétrico basado en bloques SHA256.
  * **Descifrado en RAM**: Las aplicaciones descifran el archivo `.env.enc` en memoria en tiempo de ejecución sin escribir texto plano al disco, previniendo la fuga de credenciales de base de datos a usuarios finales.
* **Hashing de Contraseñas**:
  * Contraseñas de acceso administrativo encriptadas de forma inmutable mediante **bcrypt** con salting dinámico.
* **Búsqueda Tolerante a Formatos (Format-Agnostic)**:
  * El motor de consultas realiza limpieza de strings en caliente (remoción de puntos, guiones y espacios en base de datos), permitiendo que formatos como ` 12.345.678-5`, `12345678-5` y `123456785` coincidan de manera idéntica y transparente.
* **Priorización de Estados**:
  * Ante la existencia de RUTs duplicados en bases legacy, el repositorio prioriza siempre el registro en estado **Activo**, evitando bloqueos involuntarios.

---

## 📂 Estructura del Proyecto

```
Codigo sistema de vales/
├── config/                 # Conexión SQLAlchemy y desencriptador de entorno (crypto, database, settings)
├── models/                 # Modelos ORM relacionales (Administrador, Trabajador, Area, Colacion, tiene, pertenece)
├── database/               # Patrón Repository para operaciones CRUD desacopladas de la UI (vale_repo, etc.)
├── FrontEnd/               # Vistas e interfaces PyQt6 QSS (Teclado_new.py, cocina_main_window.py, etc.)
├── GenImagen/              # Lógica de renderizado de protectores de pantalla del Tótem con minutas semanales
├── logs/                   # Registro de errores y trazabilidad (sistema.log)
├── main*.py                # Puntos de entrada ejecutables para cada módulo
├── requirements.txt        # Dependencias del proyecto
├── .env.example            # Plantilla de configuración de variables de entorno
└── Casino_Installer_Script.iss # Script de compilación de Inno Setup
```

---

## 🛠️ Instalación y Configuración Rápida

### 1. Requisitos Previos
* **Python 3.10+** (Asegúrate de marcar "Add Python to PATH" durante la instalación).
* **PostgreSQL 14+** y **pgAdmin 4**.

### 2. Configurar el Entorno Virtual (venv)
Abre la terminal en la raíz del proyecto y ejecuta:
```powershell
# Crear entorno virtual
python -m venv venv

# Activar el entorno virtual
venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt
```

### 3. Configurar Variables de Entorno
1. Duplica el archivo `.env.example` y cámbiale el nombre a `.env`.
2. Edita los parámetros con los datos de tu servidor local PostgreSQL (IP, usuario, clave).
3. **Cifrar la configuración**: Haz doble clic sobre el archivo `encriptar_env.py` (o ejecuta `python encriptar_env.py` en la consola). El archivo `.env` plano desaparecerá y se generará el archivo cifrado `.env.enc`.

### 4. Inicializar y Sembrar la Base de Datos
1. Ejecuta `create_database.bat` (o crea la base de datos `vales` manualmente en pgAdmin).
2. Ejecuta el seeder para crear las tablas relacionales e insertar los datos de prueba iniciales:
   ```powershell
   python init_db.py
   ```

---

## 🏁 Comandos de Ejecución

Con el entorno virtual activo (`venv`), ejecuta cualquiera de los siguientes comandos según el módulo que desees probar:

| Aplicación / Acción | Comando a Ejecutar |
| :--- | :--- |
| **Tótem de Casino (Autoservicio)** | `python main.py` |
| **Panel de Administración General** | `python main_admin.py` |
| **Monitor de Cocina (Cocineras)** | `python main_cocina.py` |
| **Panel de Reportes Financieros SAP** | `python main_reportes.py` |
| **Cifrar / Descifrar Configuración** | `python encriptar_env.py` |

---

## 📦 Empaquetado y Distribución

Para generar los archivos ejecutables independientes (`.exe`) sin necesidad de instalar Python en los clientes, utiliza **PyInstaller**:

```powershell
pyinstaller --clean --noconfirm -F --name "Casino_Totem" --icon "images/logo_fishes.ico" --add-data "images;images" main.py
pyinstaller --clean --noconfirm -F --name "Casino_Admin" --icon "images/logo_fishes.ico" --add-data "images;images" main_admin.py
pyinstaller --clean --noconfirm -F --name "Casino_Cocina" --icon "images/logo_fishes.ico" --add-data "images;images" main_cocina.py
pyinstaller --clean --noconfirm -F --name "Casino_Reportes" --icon "images/logo_fishes.ico" --add-data "images;images" main_reportes.py
```

Luego, abre el archivo `Casino_Installer_Script.iss` en **Inno Setup** para compilar el asistente de instalación unificado `Instalador_Casino_Salmones.exe` listo para despliegues fuera de línea.
