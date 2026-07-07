; =====================================================================
; CASINO SALMONES ANTARTICA - INNO SETUP SCRIPT (4 MÓDULOS INDEPENDIENTES)
; =====================================================================
; Este script compila un único instalador profesional (.exe) para Windows.
; Permite instalar uno o más de los 4 módulos de manera independiente.
;
; Para usarlo:
; 1. Descarga e instala Inno Setup (https://jrsoftware.org/isdl.php).
; 2. Abre este archivo (.iss) en Inno Setup.
; 3. Asegúrate de tener los 5 ejecutables compilados en tu carpeta "dist/".
; 4. Presiona el botón de "Compile" (Play) o la tecla F9.
; 5. Generará "Instalador_Casino_Salmones.exe" en tu Escritorio.

[Setup]
AppName=Sistema de Vales de Casino Salmones
AppVersion=1.0
DefaultDirName=C:\CasinoSalmones
DefaultGroupName=Casino Salmones
UninstallDisplayIcon={app}\compilado_totem\Casino_Totem\Casino_Totem.exe
Compression=lzma2
SolidCompression=yes
OutputDir=userdesktop
OutputBaseFilename=Instalador_Casino_Salmones
SetupIconFile=images\logo_fishes.ico
DisableProgramGroupPage=yes
DisableDirPage=no

[Types]
Name: "custom"; Description: "Personalizar instalación (Seleccionar módulos)"; Flags: iscustom

[Components]
Name: "comp_totem"; Description: "1. Instalar Tótem (Pantalla Kiosko Táctil + Actualizador Automático)"; Types: custom
Name: "comp_admin"; Description: "2. Instalar Panel de Administración (Gestión de Personal y Áreas)"; Types: custom
Name: "comp_reportes"; Description: "3. Instalar Generador de Reportes SAP (Módulo de Finanzas)"; Types: custom
Name: "comp_cocina"; Description: "4. Instalar Monitor de Cocina (Monitoreo para Cocineras)"; Types: custom

[Files]
; --- 1. ARCHIVOS DEL TÓTEM DE AUTOSERVICIO Y ACTUALIZADOR ---
Source: "dist\Casino_Totem.exe"; DestDir: "{app}\compilado_totem\Casino_Totem"; Components: comp_totem; Flags: ignoreversion
Source: "dist\Casino_Actualizador.exe"; DestDir: "{app}\compilado_actualizador\Casino_Actualizador"; Components: comp_totem; Flags: ignoreversion
Source: ".env"; DestDir: "{app}\compilado_totem\Casino_Totem"; Components: comp_totem; DestName: ".env"; Flags: onlyifdoesntexist uninsneveruninstall
Source: "images\*"; DestDir: "{app}\compilado_totem\Casino_Totem\images"; Components: comp_totem; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "GenImagen\fondoMenu.jpg"; DestDir: "{app}\compilado_actualizador\Casino_Actualizador\GenImagen"; Components: comp_totem; Flags: ignoreversion
Source: "GenImagen\fondoSandwich.jpg"; DestDir: "{app}\compilado_actualizador\Casino_Actualizador\GenImagen"; Components: comp_totem; Flags: ignoreversion

; --- 2. ARCHIVOS DE ADMINISTRACIÓN GENERAL ---
Source: "dist\Casino_Admin.exe"; DestDir: "{app}\compilado_admin"; Components: comp_admin; Flags: ignoreversion
Source: ".env"; DestDir: "{app}\compilado_admin"; Components: comp_admin; DestName: ".env"; Flags: onlyifdoesntexist uninsneveruninstall

; --- 3. ARCHIVOS DE REPORTES SAP (FINANZAS) ---
Source: "dist\Casino_Reportes.exe"; DestDir: "{app}\compilado_reportes"; Components: comp_reportes; Flags: ignoreversion
Source: ".env"; DestDir: "{app}\compilado_reportes"; Components: comp_reportes; DestName: ".env"; Flags: onlyifdoesntexist uninsneveruninstall

; --- 4. ARCHIVOS DEL MONITOR DE COCINA ---
Source: "dist\Casino_Cocina.exe"; DestDir: "{app}\compilado_cocina"; Components: comp_cocina; Flags: ignoreversion
Source: ".env"; DestDir: "{app}\compilado_cocina"; Components: comp_cocina; DestName: ".env"; Flags: onlyifdoesntexist uninsneveruninstall

[Dirs]
; Directorios de red compartidos requeridos para depositar minutas Word en el Tótem
Name: "{app}\compilado_actualizador\Casino_Actualizador\genMenuNormal"; Components: comp_totem
Name: "{app}\compilado_actualizador\Casino_Actualizador\genMenuSandwich"; Components: comp_totem
Name: "{app}\compilado_actualizador\Casino_Actualizador\GenImagen"; Components: comp_totem

[Icons]
; Accesos directos condicionales en el Escritorio según los componentes seleccionados
Name: "{autodesktop}\Tótem Casino"; Filename: "{app}\compilado_totem\Casino_Totem\Casino_Totem.exe"; Components: comp_totem; IconFilename: "{app}\compilado_totem\Casino_Totem\images\logo_fishes.ico"
Name: "{autodesktop}\Administración Casino"; Filename: "{app}\compilado_admin\Casino_Admin.exe"; Components: comp_admin
Name: "{autodesktop}\Reportes SAP Casino"; Filename: "{app}\compilado_reportes\Casino_Reportes.exe"; Components: comp_reportes
Name: "{autodesktop}\Cocina Casino"; Filename: "{app}\compilado_cocina\Casino_Cocina.exe"; Components: comp_cocina

[Run]
; Opciones de arranque tras finalizar la instalación para cada componente seleccionado
Filename: "{app}\compilado_totem\Casino_Totem\Casino_Totem.exe"; Description: "Ejecutar Tótem de Autoservicio"; Flags: postinstall nowait skipifsilent unchecked; Components: comp_totem
Filename: "{app}\compilado_admin\Casino_Admin.exe"; Description: "Ejecutar Panel de Administración"; Flags: postinstall nowait skipifsilent unchecked; Components: comp_admin
Filename: "{app}\compilado_reportes\Casino_Reportes.exe"; Description: "Ejecutar Panel de Reportes SAP"; Flags: postinstall nowait skipifsilent unchecked; Components: comp_reportes
Filename: "{app}\compilado_cocina\Casino_Cocina.exe"; Description: "Ejecutar Monitor de Cocina"; Flags: postinstall nowait skipifsilent unchecked; Components: comp_cocina

[Code]
var
  AdminPage: TInputQueryWizardPage;
  ReportesPage: TInputQueryWizardPage;
  CocinaPage: TInputQueryWizardPage;

procedure InitializeWizard;
begin
  // Page for Admin credentials
  AdminPage := CreateInputQueryPage(wpSelectComponents,
    'Configuración de Administrador', 'Credenciales de acceso',
    'Por favor, defina el usuario y contraseña para el panel de Administración.');
  AdminPage.Add('Nombre de Usuario:', False);
  AdminPage.Add('Contraseña (mínimo 6 caracteres):', True);
  AdminPage.Values[0] := 'admin';
  AdminPage.Values[1] := 'admin123';

  // Page for Reportes credentials
  ReportesPage := CreateInputQueryPage(wpSelectComponents,
    'Configuración de Reportes SAP', 'Credenciales de acceso',
    'Por favor, defina el usuario y contraseña para el módulo de Reportes SAP.');
  ReportesPage.Add('Nombre de Usuario:', False);
  ReportesPage.Add('Contraseña:', True);
  ReportesPage.Values[0] := 'informe';
  ReportesPage.Values[1] := 'informe123';

  // Page for Cocina credentials
  CocinaPage := CreateInputQueryPage(wpSelectComponents,
    'Configuración de Cocina', 'Credenciales de acceso',
    'Por favor, defina el usuario y contraseña para el monitor de Cocina.');
  CocinaPage.Add('Nombre de Usuario:', False);
  CocinaPage.Add('Contraseña:', True);
  CocinaPage.Values[0] := 'cocina';
  CocinaPage.Values[1] := 'cocina123';
end;

function ShouldSkipPage(PageID: Integer): Boolean;
begin
  Result := False;
  if PageID = AdminPage.ID then
  begin
    Result := not WizardIsComponentSelected('comp_admin');
  end
  else if PageID = ReportesPage.ID then
  begin
    Result := not WizardIsComponentSelected('comp_reportes');
  end
  else if PageID = CocinaPage.ID then
  begin
    Result := not WizardIsComponentSelected('comp_cocina');
  end;
end;

procedure SetEnvValue(FileName, Key, Value: string);
var
  Lines: TArrayOfString;
  I: Integer;
  Found: Boolean;
begin
  if not FileExists(FileName) then
  begin
    SetArrayLength(Lines, 1);
    Lines[0] := Key + '=' + Value;
    SaveStringsToFile(FileName, Lines, False);
    Exit;
  end;
  
  if LoadStringsFromFile(FileName, Lines) then
  begin
    Found := False;
    for I := 0 to GetArrayLength(Lines) - 1 do
    begin
      if Pos(Key + '=', Lines[I]) = 1 then
      begin
        Lines[I] := Key + '=' + Value;
        Found := True;
        Break;
      end;
    end;
    if not Found then
    begin
      SetArrayLength(Lines, GetArrayLength(Lines) + 1);
      Lines[GetArrayLength(Lines) - 1] := Key + '=' + Value;
    end;
    SaveStringsToFile(FileName, Lines, False);
  end;
end;

procedure CurStepChanged(CurStep: TSetupStep);
var
  AdminEnvPath: string;
  ReportesEnvPath: string;
  CocinaEnvPath: string;
begin
  if CurStep = ssPostInstall then
  begin
    // Write admin env if installed
    if WizardIsComponentSelected('comp_admin') then
    begin
      AdminEnvPath := ExpandConstant('{app}\compilado_admin\.env');
      SetEnvValue(AdminEnvPath, 'ADMIN_INITIAL_USER', AdminPage.Values[0]);
      SetEnvValue(AdminEnvPath, 'ADMIN_INITIAL_PASSWORD', AdminPage.Values[1]);
    end;

    // Write reportes env if installed
    if WizardIsComponentSelected('comp_reportes') then
    begin
      ReportesEnvPath := ExpandConstant('{app}\compilado_reportes\.env');
      SetEnvValue(ReportesEnvPath, 'LOGIN_USER_REPORTES', ReportesPage.Values[0]);
      SetEnvValue(ReportesEnvPath, 'LOGIN_PASS_REPORTES', ReportesPage.Values[1]);
    end;

    // Write cocina env if installed
    if WizardIsComponentSelected('comp_cocina') then
    begin
      CocinaEnvPath := ExpandConstant('{app}\compilado_cocina\.env');
      SetEnvValue(CocinaEnvPath, 'LOGIN_USER_COCINA', CocinaPage.Values[0]);
      SetEnvValue(CocinaEnvPath, 'LOGIN_PASS_COCINA', CocinaPage.Values[1]);
    end;
  end;
end;
