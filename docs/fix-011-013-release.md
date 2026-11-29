# No.011–013 — final release candidate (not shipped)

Base: No.010 Build 4 overlay. Production baseline expected: 9025ec230a9388270dd91c6778747e60bef31631. No source data regeneration, version bump, GitHub mutation, Apple submission, or paid operation in this session.

## Catalog and access
- 19 existing breeds, five catalog poses each: sit, stand, lie down, walk, run. 95 standard stages + 8 additional coat variants = 103 active dog stages. 16 pentomino boards remain, total 119 active boards.
- FREE: 22 EASY + 24 NORMAL, and 4 rectangular pentomino boards = 50. All 19 original breeds represented. PRO: 19 HARD + 19 EXPERT + 19 MASTER and 12 dog-shaped pentomino boards = 69 additional. Future breed IDs outside the original set are Pro; no extra charge for future included breeds. Existing 50 other pose stages are retained as historical records: earned images remain viewable; saved in-progress boards can be resumed subject to the same difficulty entitlement. They are excluded from normal new-stage selection and current completion denominators. All 153 original portraits and 169 stage definitions remain intact.
- Pro access central gate in start(); no purchase entitlement from imported saves. StoreKit 2 non-consumable product ID `jp.signlink.DogPuzzleWorld.pro` (proposed). Product price obtained from Apple; Japanese price recommendation JPY 300, not registered. Verified currentEntitlements and Transaction.updates, purchase, pending/cancel/failure, restore via explicit AppStore.sync. No app server or custom account. Never force sync at ordinary launch. The actual store entitlement on offline restart must be tested on iPhone.

## Color and settings
- HARD+ uses actual palette colors in all 16 subpixels per tile; placement, snap preview and completion enforce color + shape. The 16 pure boards and EASY/NORMAL are not subject to color checks. Old completed records are preserved. A legacy wrong-color unfinished board remains editable; wrong color cannot newly count as a clear.
- Settings: operation/help, unlimited hints and no-hint exception, Pro/restore, local privacy policy, developer, actual native bundle version/build, contact email/link (provisional: verify support ownership before publishing). Existing 31px lift, 1.10 cell snap cap, return zone, opening, share, all existing portraits and save formats retained.
- Draft public privacy and support pages are included (`release-privacy.html`, `release-support.html`). They are not hosted yet. Confirm contact and contents; publish on an approved public HTTPS site and register actual URLs in App Store Connect. The app itself has offline readable privacy text.

## Verification
- Node test.cjs: all 169 tilings, legacy progress imports/restores, fixed handling. Original stage, engine, breed, portrait index byte identical to No.010.
- Node tests/release-gates.cjs: 169 canonical solutions accepted, 8,370 geometry-valid wrong-color placements and 2,266 shape-complete wrong-color boards rejected; catalog/free/pro counts, future ID, save cannot unlock purchase, mocked verified entitlement and revoked access.
- Node locale audit: 416 extracted keys, no missing rows in other 10 languages. Native-quality translations not independently reviewed.
- Node guide-render, easy-neutral, portrait-offline: pass (mock canvas/cache/network). All 306 WebP images decoded by Pillow and byte-identical to No.010.
- Chromium touch return: 12 cases, both normal/expanded trays and both return zones, EASY/NORMAL/HARD; undo, cancellation, filter reveal. Pro mock used for HARD.
- Chromium release-browser: 468 screens (13 x 12 languages x 3 font sizes, 390px); no horizontal overflow or runtime errors; purchase/restore message simulation, gates, wrong-color placement rejected, correct clear, portrait reward, historical gallery, help. Browser storage/assets and StoreKit bridge are simulated, not Apple transactions.
- Swift compiler frontend parse passed (Linux). No UIKit/StoreKit type check, Xcode archive, signed app or actual iPhone purchase/restore tested.

## Release gate (HOLD)
1. Verify app ID 6840310314, bundle jp.signlink.DogPuzzleWorld; actual next unused build; check GitHub base, no active competing build and budget. Apply overlay on isolated release branch; no main edits. Verify archive contains all 306 WebP and native StoreKit code.
2. App Store Connect: verify Paid Apps Agreement, banking/tax, product ID exact match, non-consumable, localized display name/description, price/availability and review screenshot. Register actual privacy/support URL and confirm privacy declarations. No price is hardcoded in the purchase screen.
3. TestFlight Sandbox: verified purchase, cancellation, pending/error, restore after reinstall, offline cold start after verified purchase, refund/revocation, free gates, actual iPhone gesture/zoom/return and all reward screens, memory on MASTER. Purchases/restore need connection; ordinary play is offline. Check link/share/Settings actual build string.
4. Submit the first non-consumable with the app version for App Review, after user approval. Do not publish until all checks pass.
