; CaravanGames-Setup.exe, like SteamSetup: no questions, installs for one person, adds
; Start menu and desktop shortcuts and an uninstaller. Built by build.py.
Unicode true
!include "MUI2.nsh"
Name "Caravan Games"
OutFile "${TARGET}"
InstallDir "$LOCALAPPDATA\Programs\Caravan Games"
RequestExecutionLevel user
SetCompressor /SOLID lzma
!define MUI_ICON "${ICON}"
!define MUI_UNICON "${ICON}"
!define UNINSTALL "Software\Microsoft\Windows\CurrentVersion\Uninstall\CaravanGames"

!insertmacro MUI_PAGE_INSTFILES
!define MUI_FINISHPAGE_RUN "$INSTDIR\Caravan Games.exe"
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"

Section
  SetOutPath "$INSTDIR"
  File /r "${SOURCE}/*.*"
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  CreateShortcut "$SMPROGRAMS\Caravan Games.lnk" "$INSTDIR\Caravan Games.exe"
  CreateShortcut "$DESKTOP\Caravan Games.lnk" "$INSTDIR\Caravan Games.exe"
  WriteRegStr HKCU "${UNINSTALL}" "DisplayName" "Caravan Games"
  WriteRegStr HKCU "${UNINSTALL}" "DisplayVersion" "${VERSION}"
  WriteRegStr HKCU "${UNINSTALL}" "Publisher" "Caravan Games"
  WriteRegStr HKCU "${UNINSTALL}" "DisplayIcon" "$INSTDIR\Caravan Games.exe"
  WriteRegStr HKCU "${UNINSTALL}" "UninstallString" '"$INSTDIR\Uninstall.exe"'
SectionEnd

; Downloaded games and the sign-in are kept in the person's data folder, which this leaves alone.
Section "Uninstall"
  Delete "$SMPROGRAMS\Caravan Games.lnk"
  Delete "$DESKTOP\Caravan Games.lnk"
  Delete "$INSTDIR\Uninstall.exe"
  ; only the files the launcher came with, in case someone installed into a folder of their own
  RMDir /r "$INSTDIR\resources"
  RMDir /r "$INSTDIR\locales"
  Delete "$INSTDIR\*.dll"
  Delete "$INSTDIR\*.pak"
  Delete "$INSTDIR\*.bin"
  Delete "$INSTDIR\*.dat"
  Delete "$INSTDIR\*.json"
  Delete "$INSTDIR\Caravan Games.exe"
  Delete "$INSTDIR\LICENSE"
  Delete "$INSTDIR\LICENSES.chromium.html"
  Delete "$INSTDIR\version"
  RMDir "$INSTDIR"
  DeleteRegKey HKCU "${UNINSTALL}"
SectionEnd
