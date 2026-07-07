# 📋 Instrucciones de Desarrollo y Configuración del Sistema de Vales

Esta guía detalla el proceso completo para configurar, inicializar y ejecutar el **Sistema de Vales de Casino e Imputación SAP** en tu entorno de desarrollo local.

---

## 🛠️ Requisitos Previos

Antes de comenzar, asegúrate de tener instalado el siguiente software en tu máquina:
1. **Python 3.10+**: Asegúrate de agregarlo al `PATH` del sistema durante la instalación. Puedes verificar la instalación ejecutando `python --version` en la consola.
2. **PostgreSQL (v14 o superior recomendada)**: Motor de base de datos relacional.
3. **pgAdmin 4**: Herramienta de administración visual para PostgreSQL.

> [!IMPORTANT]
> Para utilizar los scripts automatizados de creación de base de datos (`create_database.bat`), es necesario que el ejecutable `psql` de PostgreSQL esté disponible en las variables de entorno (`PATH`) de tu sistema (generalmente ubicado en `C:\Program Files\PostgreSQL\<versión>\bin`).

---

## 🚀 Instalación y Setup en Windows (PowerShell / CMD)

Sigue estos pasos en la terminal (ejecutada desde la raíz del proyecto `[RUTA_DEL_PROYECTO]`):

### 1. Creación del Entorno Virtual
Genera un entorno virtual aislado para evitar conflictos de dependencias:
```powershell
python -m venv venv
```

### 2. Activación del Entorno Virtual
* **En Windows PowerShell:**
  ```powershell
  venv\Scripts\activate
  ```
  *(Nota: Si PowerShell te arroja un error de directiva de ejecución, puedes usar `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process` antes de activar, o usar CMD).*
* **En Windows CMD:**
  ```cmd
  venv\Scripts\activate.bat
  ```

### 3. Instalación de Dependencias
Con el entorno virtual activado, instala todas las librerías necesarias especificadas en `requirements.txt`:
```powershell
pip install -r requirements.txt
```

---

## 🗄️ Configuración de la Base de Datos

El sistema está configurado para utilizar PostgreSQL de manera desacoplada a través de un archivo de entorno `.env`.

### 1. Variables de Entorno (.env)
Asegúrate de que exista el archivo `.env` en la raíz del proyecto con la siguiente estructura genérica y segura:
```env
DB_HOST=localhost
DB_PORT=5432
DB_USER=postgres
DB_PASSWORD=tu_contrasena_de_postgres
DB_NAME=vales
SQLALCHEMY_ECHO=False
DEBUG=True
# IMPRESORA_TICKET=DEFAULT
```
> [!NOTE]
> Modifica `DB_PASSWORD` con la contraseña de tu usuario local de PostgreSQL.

### 2. Creación Física de la Base de Datos
Ejecuta el script por lotes automatizado que creará la base de datos `vales` automáticamente en tu servidor PostgreSQL:
```powershell
.\create_database.bat
```
*Este script asume que `psql` está en tu `PATH` y creará la base de datos solicitando la contraseña del usuario configurado (por defecto `postgres`).*

### 3. Siembra Inicial (Seeding)
Para poblar la base de datos con las tablas relacionales y registros iniciales necesarios, ejecuta:
```powershell
python init_db.py
```
**¿Qué datos inserta este script?**
* **Administrador**: Crea la cuenta administrativa con usuario `admin` y contraseña encriptada con bcrypt `admin123`.
* **Colaciones Base**: Define los servicios disponibles en el casino:
  - `ALMUERZO O CENA` ($4.500)
  - `DESAYUNO` ($2.500)
  - `COLACIÓN` ($3.000)
* **Trabajadores de Prueba**: Inserta 5 empleados de prueba con RUTs chilenos reales válidos para poder testear inmediatamente el Tótem.
* **Áreas / Centros de Costo SAP**: Define las áreas operativas con sus correspondientes cuentas contables y centros de beneficio (CEBE) necesarios para la reportería contable de SAP (ej. Planta de Proceso, Administración, Cultivo Mar, Logística).

---

## 🔄 Migración de Datos Históricos (Opcional)

Si necesitas migrar datos antiguos desde un servidor de SQL Server, dispones de dos herramientas:
1. **`db_vales.sql`**: Script SQL compatible con PostgreSQL que contiene la estructura básica e inserciones históricas.
2. **`convertidor_sql.py`**: Script de traducción automática de sintaxis SQL Server (T-SQL) a PostgreSQL.
   - Copia tu archivo de base de datos antiguo (ej. `respaldo.sql`) en la raíz.
   - Ejecuta:
     ```powershell
     python convertidor_sql.py respaldo.sql
     ```
   - Esto generará `respaldo_postgresql.sql`, un script compatible que podrás ejecutar directamente en la Query Tool de pgAdmin sobre la base de datos `vales`.

---

## 🖥️ Ejecución de Módulos del Sistema

Cada módulo es independiente y debe ser ejecutado en el entorno virtual activo:

### 1. Tótem / Teclado de Autoservicio
Es la pantalla táctil orientada al trabajador para canjear sus vales de colación.
```powershell
python main.py
```
* **Flujo**: Abre una pantalla de inicio de sesión (`login_window.py`). Tras loguearte con las credenciales administrativas (`admin`/`admin123`), se iniciará la pantalla completa del Tótem (`Teclado_new.py`).
* **Prueba rápida**: Digita uno de los RUTs de prueba de los trabajadores creados en la siembra (ej. `12.345.678-5`) y presiona Aceptar para ver el banner de confirmación.

### 2. Panel de Administración
Herramienta administrativa para gestionar trabajadores, áreas SAP, colaciones y ver informes generales.
```powershell
python main_admin.py
```
* Requiere inicio de sesión (usa `admin`/`admin123`). Permite realizar altas, bajas y modificaciones (CRUD).

### 3. Monitor de Cocineras
Pantalla informativa optimizada para el personal de cocina que permite visualizar los vales canjeados del día y buscar trabajadores de forma ágil.
```powershell
python main_cocina.py
```
* Cuenta de acceso rápido: `cocina` / `cocina123`

### 4. Generación de Reportes SAP
Panel independiente para finanzas y contabilidad. Carga la información agrupada por área contable y exporta planillas formateadas en Excel para su imputación directa en SAP.
```powershell
python main_reportes.py
```
* Cuenta de acceso rápido: `informe` / `informe123`

---

## 📂 Estructura Resumida de Directorios

Para comprender dónde reside cada funcionalidad si deseas modificar el código:

```
Codigo sistema de vales/
├── config/                 # Conexión SQLAlchemy y variables de entorno (.settings, .database)
├── models/                 # Modelos ORM relacionales (Administrador, Trabajador, Area, Colacion, tiene, pertenece)
├── database/               # Patrón Repository. Contiene las operaciones CRUD SQL desacopladas de la UI (vale_repo, trabajador_repo, etc.)
├── FrontEnd/               # Interfaces gráficas basadas en PyQt6 (Teclado_new.py, login_window.py, admin_main_window.py, etc.)
├── GenImagen/              # Lógica para renderizar los menús semanales del casino en imágenes
├── logs/                   # Registro histórico de errores e impresión (sistema.log)
├── main*.py                # Puntos de entrada principales de cada aplicación
├── requirements.txt        # Dependencias del proyecto
└── .env                    # Credenciales configurables (no commitear a producción)
```
