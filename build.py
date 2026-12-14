#!/usr/bin/env python3
"""Builds the launcher into dist/ for Mac, Windows and Linux:  python3 build.py [mac win linux]
The app is the folder app/. It runs on Electron; put each system's Electron zip, from
github.com/electron/electron/releases, in vendor/darwin-arm64, vendor/win32-x64 and vendor/linux-x64.
Run on a Mac (the icon and the Mac app are made with its tools)."""
import glob
import json
import os
import plistlib
import shutil
import struct
import subprocess
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
APP, DIST = os.path.join(HERE, 'app'), os.path.join(HERE, 'dist')
with open(os.path.join(APP, 'package.json')) as f:
    VERSION = json.load(f)['version']
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'


def electron(folder):
    found = sorted(glob.glob(os.path.join(HERE, 'vendor', folder, 'electron-v*.zip')))
    if not found:
        raise SystemExit(f'No Electron zip in vendor/{folder}')
    return found[-1]


def icons(work):
    png = os.path.join(work, 'icon.png')
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', f'--user-data-dir={work}/profile', '--window-size=512,512',
                    '--default-background-color=00000000', f'--screenshot={png}', 'file://' + os.path.join(HERE, 'src', 'icon.svg')],
                   check=True, capture_output=True, timeout=90)
    iconset = os.path.join(work, 'icon.iconset')
    os.makedirs(iconset)
    for size in (16, 32, 128, 256):
        for scale in (1, 2):
            name = f'icon_{size}x{size}' + ('@2x' if scale == 2 else '') + '.png'
            subprocess.run(['sips', '-z', str(size * scale), str(size * scale), png, '--out', os.path.join(iconset, name)],
                           check=True, capture_output=True)
    icns = os.path.join(work, 'icon.icns')
    subprocess.run(['iconutil', '-c', 'icns', iconset, '-o', icns], check=True)
    shutil.copy(png, os.path.join(APP, 'icon.png'))
    return png, icns


def mac(icns, work):
    out = os.path.join(work, 'mac')   # the app is left only inside the installer, not as another copy on this Mac
    os.makedirs(out)
    subprocess.run(['ditto', '-x', '-k', electron('darwin-arm64'), out], check=True)
    bundle = os.path.join(out, 'Caravan Games.app')
    os.rename(os.path.join(out, 'Electron.app'), bundle)
    for extra in os.listdir(out):
        if extra != 'Caravan Games.app':
            path = os.path.join(out, extra)
            shutil.rmtree(path) if os.path.isdir(path) else os.remove(path)
    resources = os.path.join(bundle, 'Contents', 'Resources')
    os.remove(os.path.join(resources, 'default_app.asar'))
    shutil.copytree(APP, os.path.join(resources, 'app'))
    shutil.copy(icns, os.path.join(resources, 'electron.icns'))
    info = os.path.join(bundle, 'Contents', 'Info.plist')
    with open(info, 'rb') as f:
        plist = plistlib.load(f)
    plist.update(CFBundleName='Caravan Games', CFBundleDisplayName='Caravan Games', CFBundleIdentifier='games.caravan.launcher',
                 CFBundleShortVersionString=VERSION, CFBundleVersion=VERSION)
    plist.pop('ElectronAsarIntegrity', None)
    with open(info, 'wb') as f:
        plistlib.dump(plist, f)
    subprocess.run(['codesign', '--force', '--deep', '--sign', '-', bundle], check=True, capture_output=True)
    os.symlink('/Applications', os.path.join(out, 'Applications'))   # to drag the launcher onto
    subprocess.run(['hdiutil', 'create', '-volname', 'Caravan Games', '-srcfolder', out, '-ov', '-format', 'ULMO',
                    os.path.join(DIST, 'CaravanGames-Setup.dmg')], check=True, capture_output=True)


def english_only(tree):
    """English is the only language the launcher has. Leaving out Electron's others keeps Windows under 100 MB."""
    for extra in glob.glob(os.path.join(tree, 'locales', '*')):
        if os.path.basename(extra) != 'en-US.pak':
            os.remove(extra)


def small(work):
    """The same Windows and Linux downloads packed tighter. GitHub refuses ordinary files of 100 MB or more."""
    for name, out, how in (('Windows', 'CaravanGames-Windows.7z', ['--format', '7zip', '--options', '7zip:compression=lzma1,7zip:compression-level=9', '-cf']),
                           ('Linux', 'CaravanGames-Linux.tar.xz', ['--options', 'xz:compression-level=9', '-cJf'])):
        tree = os.path.join(work, 'small-' + name)
        os.makedirs(tree)
        # bsdtar reads the zip itself, so programs stay marked as programs
        subprocess.run(['bsdtar', '-xf', os.path.join(DIST, f'CaravanGames-{name}.zip'), '-C', tree], check=True)
        if name == 'Windows':
            english_only(os.path.join(tree, 'CaravanGames'))
        target = os.path.join(DIST, out)
        subprocess.run(['bsdtar', *how, target, '-C', tree, 'CaravanGames'], check=True, env={**os.environ, 'COPYFILE_DISABLE': '1'})
        if os.path.getsize(target) >= 100 * 1024 * 1024:
            print(f'{out} is 100 MB or more: GitHub will refuse it.')


def windows(png, work):
    """One setup file, made with NSIS from vendor/nsis. It installs for the person running it, without an administrator."""
    found = glob.glob(os.path.join(HERE, 'vendor', 'nsis', '**', 'mac', 'makensis'), recursive=True)
    if not found:
        print('No NSIS in vendor/nsis, so the Windows setup file was not made.')
        return
    tree = os.path.join(work, 'win')
    with zipfile.ZipFile(os.path.join(DIST, 'CaravanGames-Windows.zip')) as z:
        z.extractall(tree)
    english_only(os.path.join(tree, 'CaravanGames'))
    with open(png, 'rb') as f:
        picture = f.read()
    icon = os.path.join(work, 'icon.ico')   # an .ico can hold a PNG as it is
    with open(icon, 'wb') as f:
        f.write(struct.pack('<HHHBBBBHHII', 0, 1, 1, 0, 0, 0, 0, 1, 32, len(picture), 22) + picture)
    nsis = os.path.dirname(os.path.dirname(found[0]))
    os.chmod(found[0], 0o755)
    subprocess.run([found[0], '-V2', f'-DSOURCE={tree}/CaravanGames', f'-DICON={icon}', f'-DVERSION={VERSION}',
                    f'-DTARGET={DIST}/CaravanGames-Setup.exe', os.path.join(HERE, 'src', 'installer.nsi')],
                   check=True, env={**os.environ, 'NSISDIR': nsis})


def repack(source, target, rename, extras=()):
    """Copy an Electron zip into ours: our app added, the program renamed, file permissions kept."""
    with zipfile.ZipFile(source) as old, zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as new:
        for item in old.infolist():
            if item.filename == 'resources/default_app.asar':
                continue
            data = old.read(item)
            item.filename = 'CaravanGames/' + rename.get(item.filename, item.filename)
            item.compress_type = zipfile.ZIP_DEFLATED
            new.writestr(item, data)
        for root, _, files in os.walk(APP):
            for name in sorted(files):
                path = os.path.join(root, name)
                new.write(path, 'CaravanGames/resources/app/' + os.path.relpath(path, APP).replace(os.sep, '/'))
        for name, text, mode in extras:
            item = zipfile.ZipInfo('CaravanGames/' + name, (2026, 1, 1, 0, 0, 0))
            item.external_attr, item.compress_type = (0o100000 | mode) << 16, zipfile.ZIP_DEFLATED
            new.writestr(item, text)


INSTALL = '''#!/bin/sh
# Adds Caravan Games to your applications menu. Run it again if you move this folder.
here="$(cd "$(dirname "$0")" && pwd)"
menu="${XDG_DATA_HOME:-$HOME/.local/share}/applications"
mkdir -p "$menu"
cat > "$menu/caravan-games.desktop" <<END
[Desktop Entry]
Type=Application
Name=Caravan Games
Exec="$here/caravan-games"
Icon=$here/resources/app/icon.png
Categories=Game;
Terminal=false
END
echo "Caravan Games is in your applications menu."
'''


def main(wanted):
    os.makedirs(DIST, exist_ok=True)
    with tempfile.TemporaryDirectory() as work:
        png, icns = icons(work)
        if 'mac' in wanted:
            mac(icns, work)
        if 'win' in wanted:
            repack(electron('win32-x64'), os.path.join(DIST, 'CaravanGames-Windows.zip'), {'electron.exe': 'Caravan Games.exe'})
            windows(png, work)
        if 'linux' in wanted:
            repack(electron('linux-x64'), os.path.join(DIST, 'CaravanGames-Linux.zip'), {'electron': 'caravan-games'},
                   [('install.sh', INSTALL, 0o755)])
        if 'win' in wanted and 'linux' in wanted:
            small(work)
        shutil.copy(png, os.path.join(DIST, 'icon.png'))


if __name__ == '__main__':
    main(sys.argv[1:] or ['mac', 'win', 'linux'])
