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
assert not plistlib.loads((ios/'PrivacyInfo.xcprivacy').read_bytes())['NSPrivacyTracking']
icon=(ios/'Assets.xcassets/AppIcon.appiconset/AppIcon.png').read_bytes()
assert int.from_bytes(icon[16:20],'big')==1024 and int.from_bytes(icon[20:24],'big')==1024 and icon[25]==2
assert ET.parse(ios/'Base.lproj/LaunchScreen.storyboard')
pbx=(root/'ios/DogPuzzleWorld.xcodeproj/project.pbxproj').read_text()
assert pbx.count('PRODUCT_BUNDLE_IDENTIFIER = jp.signlink.DogPuzzleWorld;')==2,pbx.count('PRODUCT_BUNDLE_IDENTIFIER = jp.signlink.DogPuzzleWorld;')
assert pbx.count('DEVELOPMENT_TEAM = TGBNH8WJV6;')==2
assert pbx.count('CODE_SIGN_STYLE = Automatic;')==2
assert pbx.count('MARKETING_VERSION = 1.0.0;')==2
assert pbx.count('CURRENT_PROJECT_VERSION = 2;')==2
assert 'local.preview.dogpuzzleworld' not in pbx
assert 'com.tmaks.dogpuzzleworld' not in pbx
assert 'CODE_SIGNING_ALLOWED = NO;' not in pbx
print('PASS: byte-identical Web assets, Info.plist, privacy manifest, launch XML, opaque 1024 PNG, and jp.signlink.DogPuzzleWorld / TGBNH8WJV6 / 1.0.0 (2) automatic signing.')
