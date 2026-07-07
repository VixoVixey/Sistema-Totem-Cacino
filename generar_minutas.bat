@echo off
title Actualizador de Minutas y Pantallas del Casino - Salmones Antartica S.A.
color 0B
echo ======================================================================
echo    ACTUALIZADOR DE MINUTAS Y PANTALLAS - SALMONES ANTARTICA S.A.
echo ======================================================================
echo.

:: Verificar si el compilado existe
if not exist compilado_actualizador\Casino_Actualizador\Casino_Actualizador.exe (
    color 0C
    echo ERROR: No se encontro el archivo compilado Casino_Actualizador.exe.
    echo Asegurate de estar ejecutando este archivo desde la raiz del proyecto.
    echo.
    pause
    exit /b 1
)

echo [INFO] Iniciando procesamiento de minutas e imagenes...
echo.

compilado_actualizador\Casino_Actualizador\Casino_Actualizador.exe

if %ERRORLEVEL% neq 0 (
    color 0C
    echo.
    echo ERROR: Ocurrio un fallo durante la actualizacion.
    pause
    exit /b 1
)

echo.
color 0A
echo ======================================================================
echo    PROCESO COMPLETADO EXITOSAMENTE!
echo    Las pantallas del Totem han sido actualizadas con la minuta de hoy.
echo ======================================================================
echo.
ping 127.0.0.1 -n 6 > nul
