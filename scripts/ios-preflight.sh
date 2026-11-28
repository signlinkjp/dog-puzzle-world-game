#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
node test.cjs
python3 scripts/check-delivery.py
if [[ "$(uname -s)" != "Darwin" ]] || ! command -v xcodebuild >/dev/null; then
  echo 'macOS with Xcode is required for simulator build and archive.' >&2
  exit 78
fi
sdk="$(xcrun --sdk iphoneos --show-sdk-version)"
(( ${sdk%%.*} >= 26 )) || { echo 'iOS 26 SDK or later is required.' >&2; exit 78; }
dest="${DPW_SIMULATOR_DESTINATION:-generic/platform=iOS Simulator}"
out="${DPW_BUILD_OUTPUT:-$PWD/build/ios-preflight}"
xcodebuild -version
xcodebuild -project ios/DogPuzzleWorld.xcodeproj -scheme DogPuzzleWorld -destination "$dest" -derivedDataPath "$out/simulator" CODE_SIGNING_ALLOWED=NO build
xcodebuild -project ios/DogPuzzleWorld.xcodeproj -scheme DogPuzzleWorld -destination 'generic/platform=iOS' -archivePath "$out/DogPuzzleWorld.xcarchive" CODE_SIGNING_ALLOWED=NO archive
if [[ -n "${DPW_SIMULATOR_UDID:-}" ]]; then
  xcrun simctl bootstatus "$DPW_SIMULATOR_UDID" -b
  xcrun simctl install "$DPW_SIMULATOR_UDID" "$out/simulator/Build/Products/Debug-iphonesimulator/DogPuzzleWorld.app"
  xcrun simctl launch "$DPW_SIMULATOR_UDID" jp.signlink.DogPuzzleWorld
fi
