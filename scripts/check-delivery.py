import hashlib,json,plistlib,xml.etree.ElementTree as ET
from pathlib import Path
root=Path(__file__).resolve().parent.parent
web=root/'ios/DogPuzzleWorld/Web'
for f in (root/'dist').iterdir():
    if f.is_file() and not f.name.startswith('qa-'):
        assert hashlib.sha256(f.read_bytes()).digest()==hashlib.sha256((web/f.name).read_bytes()).digest(),f
ios=root/'ios/DogPuzzleWorld'
for f in [ios/'Info.plist',ios/'PrivacyInfo.xcprivacy']:
    with f.open('rb') as src: assert plistlib.load(src)
plist=plistlib.loads((ios/'Info.plist').read_bytes())
assert plist['CFBundleDisplayName']=='PENTO DOGS',plist['CFBundleDisplayName']
assert not plistlib.loads((ios/'PrivacyInfo.xcprivacy').read_bytes())['NSPrivacyTracking']
icon=(ios/'Assets.xcassets/AppIcon.appiconset/AppIcon.png').read_bytes()
assert int.from_bytes(icon[16:20],'big')==1024 and int.from_bytes(icon[20:24],'big')==1024 and icon[24]==8 and icon[25]==2
assert ET.parse(ios/'Base.lproj/LaunchScreen.storyboard')
# One real representative photo per breed: exactly 100 full + 100 thumb WebP.
webp=sorted(p.name for p in (root/'dist').glob('*.webp'))
assert len(webp)==200,len(webp)
assert sum(name.endswith('-thumb.webp') for name in webp)==100
assert sum(not name.endswith('-thumb.webp') for name in webp)==100
pbx=(root/'ios/DogPuzzleWorld.xcodeproj/project.pbxproj').read_text()
assert pbx.count('PRODUCT_BUNDLE_IDENTIFIER = jp.signlink.DogPuzzleWorld;')==2,pbx.count('PRODUCT_BUNDLE_IDENTIFIER = jp.signlink.DogPuzzleWorld;')
assert pbx.count('DEVELOPMENT_TEAM = TGBNH8WJV6;')==2
assert pbx.count('CODE_SIGN_STYLE = Automatic;')==2
assert pbx.count('MARKETING_VERSION = 1.0.1;')==2
assert pbx.count('CURRENT_PROJECT_VERSION = 12;')==2
assert 'local.preview.dogpuzzleworld' not in pbx
assert 'com.tmaks.dogpuzzleworld' not in pbx
assert 'CODE_SIGNING_ALLOWED = NO;' not in pbx
print('PASS: byte-identical Web assets, PENTO DOGS display name, privacy manifest, launch XML, opaque 8-bit 1024 PNG, 100 breed photos (200 WebP), and jp.signlink.DogPuzzleWorld / TGBNH8WJV6 / 1.0.1 (12) automatic signing.')
