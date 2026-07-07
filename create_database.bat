@echo off
REM Script para crear la base de datos PostgreSQL en Windows
REM Ejecutar: create_database.bat

echo.
echo 🔧 Creando base de datos PostgreSQL...
echo.

setlocal enabledelayedexpansion

REM Variables
set DB_NAME=vales
set DB_USER=postgres
set DB_HOST=localhost
set DB_PORT=5432

REM Crear base de datos (asume que PostgreSQL está en PATH)
psql -h %DB_HOST% -U %DB_USER% -p %DB_PORT% -tc "SELECT 1 FROM pg_database WHERE datname = '%DB_NAME%'" | findstr /R "1" >nul

if errorlevel 1 (
    echo Creando base de datos %DB_NAME%...
    psql -h %DB_HOST% -U %DB_USER% -p %DB_PORT% -c "CREATE DATABASE %DB_NAME%;"
    if !errorlevel! equ 0 (
        echo.
        echo ✅ Base de datos '%DB_NAME%' creada exitosamente
        echo.
        echo ⏭️  Siguiente paso: python init_db.py
    ) else (
        echo ❌ Error al crear la base de datos
        pause
        exit /b 1
    )
) else (
    echo ✅ Base de datos '%DB_NAME%' ya existe
    echo.
    echo ⏭️  Siguiente paso: python init_db.py
)

endlocal
pause
