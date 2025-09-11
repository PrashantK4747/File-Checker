<<<<<<< HEAD
[Setup]
AppName=File Checker
AppVersion=1.0
DefaultDirName={pf}\FileChecker
DefaultGroupName=File Checker
OutputDir=Output
OutputBaseFilename=FileCheckerInstaller
Compression=lzma
SolidCompression=yes
SetupIconFile=image.ico
CloseApplications=no

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a desktop icon"; GroupDescription: "Additional icons:"; Flags: unchecked

[Files]
; Main executable
Source: "dist\filechecker.exe"; DestDir: "{app}"; Flags: ignoreversion

; Icon file (for Start menu shortcut)
Source: "image.ico"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\File Checker"; Filename: "{app}\filechecker.exe"; IconFilename: "{app}\image.ico"
Name: "{group}\Uninstall File Checker"; Filename: "{uninstallexe}"
Name: "{userdesktop}\File Checker"; Filename: "{app}\filechecker.exe"; Tasks: desktopicon; IconFilename: "{app}\image.ico"

[Run]
Filename: "{app}\filechecker.exe"; Description: "Launch File Checker"; Flags: nowait postinstall skipifsilent
=======
[Setup]
AppName=File Checker
AppVersion=1.0
DefaultDirName={pf}\FileChecker
DefaultGroupName=File Checker
OutputDir=Output
OutputBaseFilename=FileCheckerInstaller
Compression=lzma
SolidCompression=yes
SetupIconFile=image.ico
CloseApplications=no

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a desktop icon"; GroupDescription: "Additional icons:"; Flags: unchecked

[Files]
; Main executable
Source: "dist\filechecker.exe"; DestDir: "{app}"; Flags: ignoreversion

; Icon file (for Start menu shortcut)
Source: "image.ico"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\File Checker"; Filename: "{app}\filechecker.exe"; IconFilename: "{app}\image.ico"
Name: "{group}\Uninstall File Checker"; Filename: "{uninstallexe}"
Name: "{userdesktop}\File Checker"; Filename: "{app}\filechecker.exe"; Tasks: desktopicon; IconFilename: "{app}\image.ico"

[Run]
Filename: "{app}\filechecker.exe"; Description: "Launch File Checker"; Flags: nowait postinstall skipifsilent
>>>>>>> 358eb2e (Initial commit)
