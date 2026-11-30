"""Generate the small dependency-free Xcode project and shared scheme."""
from pathlib import Path
import xml.etree.ElementTree as ET
project=Path("ios/DogPuzzleWorld.xcodeproj")
def id(n): return f'{n:024X}'
i=id
files={10:('AppDelegate.swift','sourcecode.swift'),11:('Assets.xcassets','folder.assetcatalog'),
       12:('Base.lproj/LaunchScreen.storyboard','file.storyboard'),
       13:('PrivacyInfo.xcprivacy','text.xml'),14:('Web','folder'),15:('Info.plist','text.plist.xml')}
lines=[]
def add(n,entry):lines.append(f'{i(n)} = {{ {entry} }};')
def arr(*items):return '('+','.join(i(n) for n in items)+',)'
for n,(path,kind) in files.items():
    add(n,f'isa = PBXFileReference; lastKnownFileType = {kind}; path = "{path}"; sourceTree = "<group>";')
for n in range(10,15):add(n+20,f'isa = PBXBuildFile; fileRef = {i(n)};')
add(16,'isa = PBXFileReference; explicitFileType = wrapper.application; path = DogPuzzleWorld.app; sourceTree = BUILT_PRODUCTS_DIR;')
add(2,f'isa = PBXGroup; children = {arr(3,4)}; sourceTree = "<group>";')
add(3,f'isa = PBXGroup; children = {arr(*files)}; path = DogPuzzleWorld; sourceTree = "<group>";')
add(4,f'isa = PBXGroup; children = {arr(16)}; name = Products; sourceTree = "<group>";')
add(5,f'isa = PBXSourcesBuildPhase; buildActionMask = 2147483647; files = {arr(30)}; runOnlyForDeploymentPostprocessing = 0;')
add(6,f'isa = PBXResourcesBuildPhase; buildActionMask = 2147483647; files = {arr(31,32,33,34)}; runOnlyForDeploymentPostprocessing = 0;')
add(8,'isa = PBXFrameworksBuildPhase; buildActionMask = 2147483647; files = (); runOnlyForDeploymentPostprocessing = 0;')
add(7,f'isa = PBXNativeTarget; buildConfigurationList = {i(42)}; buildPhases = {arr(5,8,6)}; buildRules = (); dependencies = (); name = DogPuzzleWorld; productName = DogPuzzleWorld; productReference = {i(16)}; productType = "com.apple.product-type.application";')
add(1,f'isa = PBXProject; attributes = {{ LastUpgradeCheck = 2600; }}; buildConfigurationList = {i(41)}; compatibilityVersion = "Xcode 14.0"; developmentRegion = en; hasScannedForEncodings = 0; knownRegions = (en,Base,); mainGroup = {i(2)}; productRefGroup = {i(4)}; projectDirPath = ""; projectRoot = ""; targets = {arr(7)};')
settings={
 'ASSETCATALOG_COMPILER_APPICON_NAME':'AppIcon','TARGETED_DEVICE_FAMILY':'1','IPHONEOS_DEPLOYMENT_TARGET':'17.0',
 'INFOPLIST_FILE':'DogPuzzleWorld/Info.plist','GENERATE_INFOPLIST_FILE':'NO','MARKETING_VERSION':'1.0.0',
 'CURRENT_PROJECT_VERSION':'10','PRODUCT_BUNDLE_IDENTIFIER':'jp.signlink.DogPuzzleWorld',
 'DEVELOPMENT_TEAM':'TGBNH8WJV6','CODE_SIGN_STYLE':'Automatic',
 'PRODUCT_NAME':'"$(TARGET_NAME)"','SWIFT_VERSION':'5.0',
 'SUPPORTS_MACCATALYST':'NO','SUPPORTED_PLATFORMS':'"iphoneos iphonesimulator"','SDKROOT':'iphoneos'}
for n,name in [(43,'Debug'),(44,'Release'),(45,'Debug'),(46,'Release')]:
    fields=settings if n>=45 else {'CLANG_ENABLE_MODULES':'YES','SDKROOT':'iphoneos'}
    add(n,'isa = XCBuildConfiguration; buildSettings = { '+''.join(f'{key} = {value}; ' for key,value in fields.items())+f'}}; name = {name};')
for n,pair in [(41,(43,44)),(42,(45,46))]:add(n,f'isa = XCConfigurationList; buildConfigurations = {arr(*pair)}; defaultConfigurationIsVisible = 0; defaultConfigurationName = Release;')
(project/'project.pbxproj').write_text('// !$*UTF8*$!\n{ archiveVersion = 1; classes = {}; objectVersion = 56; objects = {\n'+'\n'.join(lines)+'\n}; rootObject = '+i(1)+'; }\n')
scheme=ET.Element('Scheme', version='1.7', LastUpgradeVersion='2600')
build=ET.SubElement(scheme,'BuildAction',parallelizeBuildables='YES',buildImplicitDependencies='YES')
entries=ET.SubElement(build,'BuildActionEntries')
entry=ET.SubElement(entries,'BuildActionEntry',buildForTesting='YES',buildForRunning='YES',buildForProfiling='YES',buildForArchiving='YES',buildForAnalyzing='YES')
def reference(element):
    ET.SubElement(element,'BuildableReference',BuildableIdentifier='primary',BlueprintIdentifier=i(7),BuildableName='DogPuzzleWorld.app',BlueprintName='DogPuzzleWorld',ReferencedContainer='container:DogPuzzleWorld.xcodeproj')
reference(entry)
ET.SubElement(scheme,'TestAction',buildConfiguration='Debug')
launch=ET.SubElement(scheme,'LaunchAction',buildConfiguration='Debug',selectedDebuggerIdentifier='Xcode.DebuggerFoundation.Debugger.LLDB',selectedLauncherIdentifier='Xcode.DebuggerFoundation.Launcher.LLDB')
reference(ET.SubElement(launch,'BuildableProductRunnable',runnableDebuggingMode='0'))
ET.SubElement(scheme,'AnalyzeAction',buildConfiguration='Debug')
ET.SubElement(scheme,'ArchiveAction',buildConfiguration='Release',revealArchiveInOrganizer='YES')
ET.indent(scheme)
ET.ElementTree(scheme).write(project/'xcshareddata/xcschemes/DogPuzzleWorld.xcscheme',xml_declaration=True,encoding='UTF-8')
