#define MyAppName "Tray Translator"
#define MyAppVersion "0.1.0"
#define MyAppPublisher "Tray Translator"
#define MyAppExeName "TrayTranslator.exe"
#define MySourceExe "..\dist\TrayTranslator.exe"
#define MyIconFile "..\assets\tray_translator.ico"

[Setup]
AppId={{A99E7202-F6D6-4EC3-81E9-81C0B60C90FD}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\Tray Translator
DefaultGroupName={#MyAppName}
SetupIconFile={#MyIconFile}
DisableDirPage=no
DisableProgramGroupPage=no
OutputDir=..\installer-output
OutputBaseFilename=TrayTranslatorSetup
Compression=lzma
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
ArchitecturesInstallIn64BitMode=x64
UninstallDisplayIcon={app}\{#MyAppExeName}
SetupLogging=yes

[Languages]
Name: "chinesesimp"; MessagesFile: "compiler:Languages\ChineseSimplified.isl"

[Tasks]
Name: "desktopicon"; Description: "创建桌面快捷方式"; GroupDescription: "附加快捷方式："; Flags: unchecked

[Files]
Source: "{#MySourceExe}"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; IconFilename: "{app}\{#MyAppExeName}"
Name: "{group}\卸载 {#MyAppName}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; IconFilename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "启动 {#MyAppName}"; Flags: nowait postinstall skipifsilent

[Code]
var
  CacheInfoPage: TOutputMsgWizardPage;

function CacheDir(Param: string): string;
begin
  Result := ExpandConstant('{userappdata}\PythonTrayTranslator');
end;

procedure InitializeWizard;
begin
  CacheInfoPage := CreateOutputMsgPage(
    wpSelectDir,
    '缓存目录说明',
    '软件设置和翻译历史不会保存在安装目录中。',
    '安装目录：上一页选择的目录。' + #13#10#13#10 +
    '缓存 / 配置目录：' + #13#10 +
    ExpandConstant('{userappdata}\PythonTrayTranslator') + #13#10#13#10 +
    '该目录会生成这些文件：' + #13#10 +
    'settings.json' + #13#10 +
    'history.sqlite3' + #13#10#13#10 +
    '卸载软件时不会自动删除该目录，因此重装后可继续保留配置和历史记录。'
  );
end;
