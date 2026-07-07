# 🛠️ Guía de Arquitectura Técnica y Resolución de Problemas (Troubleshooting)

Este documento sirve como manual técnico y mapa de referencia para comprender, mantener y solucionar fallas en el **Sistema de Vales de Casino e Imputación SAP**. Su propósito es darte total independencia para que conozcas la estructura de tu código, dónde reside cada funcionalidad y cómo actuar ante eventualidades en producción.

---

## 📂 1. Estructura del Proyecto: ¿Dónde está cada módulo?

El código se organiza bajo el patrón de diseño **Capa de Presentación ➜ Capa de Lógica de Negocio (Repositories) ➜ Capa de Modelos (ORM)**.

### A. Puntos de Entrada Principales (Raíz)
* **[main.py](./main.py)**: Arranca el **Tótem de Autoservicio del Casino**. Instancia la pantalla táctil y controla excepciones fatales al inicio.
* **[main_admin.py](./main_admin.py)**: Arranca el **Panel de Administración General de la Oficina**. Controla la autenticación de administradores (`bcrypt`).
* **[main_reportes.py](./main_reportes.py)**: Arranca el **Panel de Reportería SAP Independiente** (Finanzas) mediante login restringido (`informe` / `informe123`).
* **[main_cocina.py](./main_cocina.py)**: Arranca el **Panel de Monitoreo de Cocina** (Cocineras) mediante login restringido (`cocina` / `cocina123`).
* **[init_db.py](./init_db.py)**: Seeder y creador de base de datos. Borra las tablas, las vuelve a crear y siembra datos iniciales válidos.

### B. Capa de Presentación o Interfaces ([FrontEnd/](./FrontEnd/))
* **[Teclado_new.py](./FrontEnd/Teclado_new.py)**: Contiene toda la lógica del **Tótem táctil** (teclado virtual, control de screensaver, transiciones de doble confirmación "¿ERES TÚ?" y simulación de boleta en cp850).
* **[admin_main_window.py](./FrontEnd/admin_main_window.py)**: La interfaz del administrador. Maneja las pestañas de Trabajadores, Áreas SAP, Colaciones e Informes, con sus modales de edición (CRUD).
* **[reportes_main_window.py](./FrontEnd/reportes_main_window.py)**: La interfaz dedicada a finanzas. Renderiza los balances de costos y exporta la planilla Excel SAP formateada con `openpyxl`.
* **[cocina_main_window.py](./FrontEnd/cocina_main_window.py)**: La interfaz del personal de cocina. Muestra en tiempo real la lista de trabajadores con buscador dinámico y sus badges de vales del día.
* **[login_window.py](./FrontEnd/login_window.py)**: Ventana de Login del panel administrativo.

### C. Capa de Lógica de Datos y Consultas ([database/](./database/))
Esta capa aísla la base de datos de la interfaz de usuario. Ninguna ventana escribe código SQL directo, sino que llama a estos repositorios:
* **[vale_repo.py](./database/vale_repo.py)**:
  * Emite el vale físico en base de datos (`registrar_vale`).
  * Realiza la validación temporal de doble canjeo del día actual (`trabajador_tiene_vale_hoy`).
  * Genera el reporte agrupado por área con costos contables para SAP (`obtener_reporte_sap`).
* **[trabajador_repo.py](./database/trabajador_repo.py)**: Búsquedas de trabajadores por RUT (con replace SQL para ignorar formatos) e inner-join con `Area` y `Pertenece`.
* **[area_repo.py](./database/area_repo.py)**: ABM y listados de centros de costos SAP.
* **[colacion_repo.py](./database/colacion_repo.py)**: Consulta y edición de servicios de casino.
* **[administrador_repo.py](./database/administrador_repo.py)**: Maneja los usuarios del panel administrativo y el hashing de claves mediante `bcrypt`.

### D. Capa de Modelos ORM ([models/](./models/))
Mapeo exacto de las tablas de base de datos relacional PostgreSQL a objetos de Python:
* `Trabajador` ➜ [trabajador.py](./models/trabajador.py)
* `Area` ➜ [area.py](./models/area.py)
* `Colacion` ➜ [colacion.py](./models/colacion.py)
* `Pertenece` (Relación Trabajador ➜ Área) ➜ [pertenece.py](./models/pertenece.py)
* `Tiene` (Transacciones de vales emitidos) ➜ [tiene.py](./models/tiene.py)

### E. Utilidades y Configuración (Raíz y `config/`)
* **[utils.py](./utils.py)**:
  * Algoritmo de RUT chileno (Módulo 11) de validación y formateo.
  * Lógica de impresión física en lenguaje RAW Windows (`enviar_a_impresora_fisica`).
  * Inicializador de Bitácora (Logs).
* **[database.py](./config/database.py)**: Crea la conexión canonical de SQLAlchemy `engine` y la factoría de sesiones `SessionLocal`.
* **[.env](./.env)**: Archivo con las credenciales de conexión del servidor de base de datos (IP, puerto, clave) y el nombre de la impresora de tickets física.

---

## 🔄 2. Flujo de Datos del Canje: ¿Qué pasa cuando el Tótem emite un Vale?

Para tu examen, es vital explicar cómo interactúan los componentes en un evento real:

```mermaid
sequenceDiagram
    autonumber
    actor T as Trabajador
    participant UI as Teclado_new (Tótem)
    participant U as utils.py (Validador)
    participant TR as TrabajadorRepository
    participant VR as ValeRepository
    participant DB as PostgreSQL
    participant PR as Impresora / Consola

    T->>UI: Digita RUT + Selecciona Comida (Aceptar)
    UI->>U: validar_rut_chileno(raw_rut)
    Note over U: Aplica algoritmo matemático Módulo 11
    U-->>UI: RUT es Válido
    UI->>TR: obtener_con_area(db, rut_formateado)
    TR->>DB: Query con replace() (ignora puntos/guiones)
    DB-->>TR: Retorna Trabajador Activo + Área SAP
    TR-->>UI: Retorna Datos
    UI->>VR: trabajador_tiene_vale_hoy(db, rut)
    VR->>DB: Count de vales en rango 00:00:00 - 23:59:59
    DB-->>VR: Retorna 0 (No tiene vales)
    VR-->>UI: Permitir Canje (TieneVale = False)
    
    UI->>UI: Oculta Teclado ➜ Muestra "¿ERES TÚ? [NOMBRE]"
    T->>UI: Presiona [ SÍ, SOY YO ]
    
    UI->>VR: registrar_vale(db, rut, colacion_id, area_id)
    VR->>DB: INSERT INTO tiene (fecha, valor, ...)
    DB-->>VR: Confirmado (Commit)
    VR-->>UI: Retorna Vale guardado (codigo_t)
    
    UI->>PR: imprimir_ticket_simulado()
    Note over PR: Codifica en cp850 RAW y envía a ticketera
    UI-->>T: Muestra Banner Verde: "¡VALE EMITIDO!"
```

---

## 🛠️ 3. Guía de Resolución de Fallas (Troubleshooting)

Si el sistema presenta una falla en producción, aquí tienes el procedimiento para diagnosticar y corregir cada problema común:

### 🚨 Falla 1: Al presionar "Aceptar" en el Tótem, el banner muestra "ERROR AL ACCEDER A LA BASE DE DATOS"
* **Causa**: El programa cliente perdió conexión con el servidor PostgreSQL o el servicio de base de datos está detenido.
* **Solución**:
  1. Ve al computador del servidor de base de datos.
  2. Presiona `Win + R`, escribe `services.msc` y presiona Enter.
  3. Busca el servicio **`postgresql-x64-XX`** (donde XX es la versión). Asegúrate de que esté en estado **"En Ejecución"**. Si está detenido, haz clic derecho y selecciona **"Iniciar"**.
  4. Si la base de datos corre en otro computador, verifica la red: abre CMD y haz ping a la IP del servidor.
  5. Abre el archivo [.env](./.env) en el Tótem y verifica que la IP `DB_HOST`, puerto `DB_PORT`, usuario `DB_USER` y clave `DB_PASSWORD` coincidan con el servidor de producción.

### 🚨 Falla 2: El Tótem muestra "FALLA DE IMPRESORA - TICKET NO EMITIDO" en pantalla (Mecanismo de Autoprotección)
* **Causa**: La aplicación no pudo enviar la orden de impresión a la ticketera física (debido a problemas de red, desconexión física o nombres incorrectos), por lo que el sistema **deshizo la transacción en PostgreSQL para evitar bloquear al trabajador**.
* **Solución de Código (Mecanismo de Autoprotección en Caliente)**:
  1. En `Teclado_new.py`, el método `confirmar_transaccion()` ejecuta `self.imprimir_ticket_simulado()`.
  2. Si la impresora física falla, la función devuelve `False`.
  3. El sistema entra en modo de recuperación: ejecuta `db.delete(vale)` y `db.commit()` en PostgreSQL para eliminar el vale del sistema, y muestra el aviso en pantalla: `"FALLA DE IMPRESORA - TICKET NO EMITIDO. INTENTE OTRA VEZ."`. De esta forma, el trabajador no queda bloqueado y puede volver a intentar cuando la impresora esté reparada.

* **Solución de Software (Librerías y Dependencias de Windows)**:
  1. **Error `ModuleNotFoundError: No module named 'win32print'`**:
     * **Causa**: La librería `pywin32` no está instalada en el entorno virtual.
     * **Solución**: Abre la consola de comandos en la carpeta raíz y corre:
       ```powershell
       venv\Scripts\pip.exe install pywin32
       ```
  2. **Error `win32print.error: (1801, 'OpenPrinter', 'The printer name is invalid.')`**:
     * **Causa**: El nombre definido en la variable `IMPRESORA_TICKET` del archivo [.env](./.env) no coincide exactamente con el del sistema operativo.
     * **Solución**: Abre el Panel de Control en Windows -> *Dispositivos e Impresoras*, copia el nombre exacto de la impresora de tickets y reemplázalo en el archivo `.env`:
       ```env
       IMPRESORA_TICKET=Nombre_Exacto_De_Tu_Impresora
       ```
  3. **Error `DLL Load Failed: The specified module could not be found` (Falla de registro de pywin32)**:
     * **Causa**: Windows no encuentra los archivos binarios de soporte de pywin32 en las variables de sistema.
     * **Solución**: Ejecuta el script post-instalación de la librería para registrar las DLLs en el sistema operativo:
       ```powershell
       venv\Scripts\python.exe venv\Scripts\pywin32_postinstall.py -install
       ```
       Si persiste, copia los archivos `pywintypesXX.dll` desde `venv\Lib\site-packages\pywin32_system32\` y pégalos en la carpeta raíz del entorno virtual (`venv\Scripts\`) o en `C:\Windows\System32\`.

* **Solución de Hardware (Problemas de Impresión Física)**:
  1. **La impresora imprime caracteres extraños (ej: `Ã±`, `Ã³`, `Â$`)**:
     * **Causa**: La función `enviar_a_impresora_fisica` codifica el texto en formato **`cp850`** (Page Code Latinoamericano). Si la impresora física está configurada por hardware con otra tabla de caracteres (ej: PC437 de USA), no interpretará las tildes ni la "ñ".
     * **Solución**: Abre la utilidad de configuración de fábrica de tu impresora térmica (ej. Epson Utility o 3nStar Tool) o modifica sus DIP-Switches físicos, y establece la tabla de caracteres interna en **`Page Code 2 (Multilingual / CP850)`**.
  2. **La impresora escribe el ticket pero no corta el papel al finalizar**:
     * **Causa**: El comando enviado al final de la cadena de texto RAW es `\n\n\n\n\n\x1dV\x01` (secuencia estándar de corte ESC/POS). Si la ticketera no tiene cortador automático o no reconoce comandos ESC/POS, imprimirá estos comandos como caracteres de basura.
     * **Solución**: Verifica que la impresora esté en modo de emulación RAW/ESC/POS y tenga la opción de autocorte habilitada en su driver de Windows.

### 🚨 Falla 3: Un trabajador ingresa su RUT válido y el sistema dice "R.U.T. NO REGISTRADO"
* **Causa**: El RUT del trabajador no está registrado en la base de datos o no tiene una relación de pertenencia de área asignada (`INNER JOIN` vacío).
* **Solución**:
  1. Abre el **Panel de Administración** (`main_admin.py`).
  2. Ve a la pestaña **Trabajadores** y busca el RUT.
  3. Si no existe, créalo y asegúrate de **asignarle un Centro de Costo (Área)** en el menú desplegable. Si queda sin área asignada, el Tótem no sabrá a quién cobrarle el consumo en el balance contable y bloqueará el retiro.
  4. Si el trabajador está registrado pero figura como "Inactivo" (desactivado), edita su registro y cambia su estado a **Activo** para habilitar sus consumos.

### 🚨 Falla 4: El Tótem permite a un empleado retirar dos almuerzos el mismo día
* **Causa**: Se modificó la validación diaria o el huso horario de la máquina base tiene un desfase crítico.
* **Solución**:
  1. El control de dobles retiros reside en `ValeRepository.trabajador_tiene_vale_hoy` ([vale_repo.py](./database/vale_repo.py#L50-L84)).
  2. El repositorio obtiene el rango del día actual calculando desde las `00:00:00` hasta las `23:59:59` del servidor local. Verifica que la fecha y hora de la máquina del servidor de base de datos esté correctamente sincronizada y no en una zona horaria distinta.

---

## 📦 4. Cómo re-compilar la aplicación para producción (.exe)

Si realizas cambios en el código (por ejemplo, cambiar el diseño, los colores de los botones o ajustar estilos) y deseas volver a empaquetar el software en ejecutables para producción, sigue estos pasos:

1. Asegúrate de tener activado el entorno virtual y de instalar PyInstaller:
   ```powershell
   venv\Scripts\activate
   pip install pyinstaller
   ```
2. Ejecuta los siguientes comandos desde la carpeta raíz del proyecto para recompilar los tres sistemas principales:
   * **Recompilar el Tótem**:
     ```powershell
     pyinstaller --clean --noconfirm -F --name "Casino_Totem" --icon "images/logo_fishes.ico" --add-data "images;images" main.py
     ```
   * **Recompilar el Panel de Administración**:
     ```powershell
     pyinstaller --clean --noconfirm -F --name "Casino_Admin" --icon "images/logo_fishes.ico" --add-data "images;images" main_admin.py
     ```
   * **Recompilar el Panel de Cocina**:
     ```powershell
     pyinstaller --clean --noconfirm -F --name "Casino_Cocina" --icon "images/logo_fishes.ico" --add-data "images;images" main_cocina.py
     ```
3. Los ejecutables finales listos para ser distribuidos aparecerán dentro de la carpeta **`dist/`** en el directorio raíz de tu proyecto.
