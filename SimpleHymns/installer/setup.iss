[Setup]
AppId=SimpleHymns
AppName=SimpleHymns
AppVersion=1.14.0
DefaultDirName={localappdata}\Programs\SimpleHymns
DefaultGroupName=SimpleHymns
PrivilegesRequired=lowest
OutputDir=..\dist
OutputBaseFilename=SimpleHymns-Setup
Compression=lzma2
SolidCompression=yes
UninstallDisplayIcon={app}\SimpleHymns.exe
[Files]
Source: "..\dist\SimpleHymns\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{group}\SimpleHymns"; Filename: "{app}\SimpleHymns.exe"
Name: "{userdesktop}\SimpleHymns"; Filename: "{app}\SimpleHymns.exe"
