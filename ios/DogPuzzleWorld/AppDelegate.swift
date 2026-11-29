import UIKit
import WebKit
import UniformTypeIdentifiers
import AVFAudio
import StoreKit

@main
final class AppDelegate: UIResponder, UIApplicationDelegate {
    var window: UIWindow?

    func application(_ application: UIApplication,
                     didFinishLaunchingWithOptions options: [UIApplication.LaunchOptionsKey: Any]?) -> Bool {
        try? AVAudioSession.sharedInstance().setCategory(.ambient)
        let window = UIWindow(frame: UIScreen.main.bounds)
        window.rootViewController = GameViewController()
        window.makeKeyAndVisible()
        self.window = window
        return true
    }
}

private final class LocalGameScheme: NSObject, WKURLSchemeHandler {
    private let resources = Bundle.main.url(forResource: "Web", withExtension: nil)
    private let fileTypes = [
        "html": "text/html", "css": "text/css", "js": "text/javascript",
        "json": "application/json", "webmanifest": "application/manifest+json",
        "png": "image/png", "webp": "image/webp", "svg": "image/svg+xml", "pdf": "application/pdf"
    ]

    func webView(_ webView: WKWebView, start task: WKURLSchemeTask) {
        guard let url = task.request.url, url.host == "game",
              task.request.httpMethod == "GET",
              let directory = resources else {
            task.didFailWithError(URLError(.unsupportedURL))
            return
        }
        let name = url.lastPathComponent.isEmpty ? "index.html" : url.lastPathComponent
        let path = directory.appendingPathComponent(name, isDirectory: false)
        guard url.path == "/" || url.path == "/" + name,
              let mimeType = fileTypes[path.pathExtension],
              let data = try? Data(contentsOf: path) else {
            task.didFailWithError(URLError(.fileDoesNotExist))
            return
        }
        let response = URLResponse(url: url, mimeType: mimeType, expectedContentLength: data.count,
                                   textEncodingName: mimeType.hasPrefix("image/") ? nil : "utf-8")
        task.didReceive(response)
        task.didReceive(data)
        task.didFinish()
    }

    func webView(_ webView: WKWebView, stop task: WKURLSchemeTask) {}
}

private final class MessageRelay: NSObject, WKScriptMessageHandler {
    weak var target: GameViewController?

    func userContentController(_ controller: WKUserContentController, didReceive message: WKScriptMessage) {
        guard message.frameInfo.isMainFrame,
              message.frameInfo.request.url?.scheme == "dogpuzzle",
              message.frameInfo.request.url?.host == "game" else { return }
        target?.receive(message.body)
    }
}

final class GameViewController: UIViewController, WKNavigationDelegate, UIDocumentPickerDelegate, WKUIDelegate {
    private var webView: WKWebView!
    private let relay = MessageRelay()
    private let limit = 2_000_000
    // Non-consumable. Register this exact product ID in App Store Connect before release.
    private let proProductID = "jp.signlink.DogPuzzleWorld.pro"
    private var proProduct: Product?
    private var proEntitled = false
    private var proBusy = false
    private var proResult = ""
    private var proUpdates: Task<Void, Never>?

    // StoreKit's verified transaction, not an imported save or an editable JS flag,
    // is the source of entitlement. No AppStore.sync() on launch.
    private func refreshEntitlement() async {
        var owned = false
        for await result in StoreKit.Transaction.currentEntitlements {
            guard case .verified(let transaction) = result,
                  transaction.productID == proProductID,
                  transaction.productType == .nonConsumable,
                  transaction.revocationDate == nil else { continue }
            owned = true
        }
        proEntitled = owned
    }
    private func publishProState() {
        var state: [String: Any] = ["entitled": proEntitled, "busy": proBusy, "result": proResult,
            "version": Bundle.main.object(forInfoDictionaryKey: "CFBundleShortVersionString") as? String ?? "",
            "build": Bundle.main.object(forInfoDictionaryKey: "CFBundleVersion") as? String ?? ""]
        if let product = proProduct { state["price"] = product.displayPrice }
        guard let data = try? JSONSerialization.data(withJSONObject: state),
              let json = String(data: data, encoding: .utf8) else { return }
        evaluate("window.dogProState?.(\(json))")
    }
    private func beginProUpdates() {
        proUpdates = Task { [weak self] in
            for await result in StoreKit.Transaction.updates {
                guard !Task.isCancelled, let self else { return }
                guard case .verified(let transaction) = result, transaction.productID == self.proProductID else { continue }
                await self.refreshEntitlement()
                await transaction.finish()
                self.publishProState()
            }
        }
    }
    private func runProAction(_ action: String) {
        guard !proBusy else { return }
        proBusy = true; proResult = ""; publishProState()
        Task { [weak self] in
            guard let self else { return }
            defer { self.proBusy = false; self.publishProState() }
            do {
                if action == "proStatus" {
                    await self.refreshEntitlement()
                    self.proProduct = try await Product.products(for: [self.proProductID]).first(where: { $0.id == self.proProductID && $0.type == .nonConsumable })
                } else if action == "proEntitlement" {
                    await self.refreshEntitlement()
                } else if action == "proRestore" {
                    try await AppStore.sync()
                    await self.refreshEntitlement()
                    self.proResult = self.proEntitled ? "success" : "none"
                } else if action == "proPurchase" {
                    await self.refreshEntitlement()
                    if self.proEntitled { self.proResult = "success"; return }
                    guard let product = self.proProduct, product.id == self.proProductID, product.type == .nonConsumable else { self.proResult = "error"; return }
                    switch try await product.purchase() {
                    case .success(let verification):
                        guard case .verified(let transaction) = verification,
                              transaction.productID == self.proProductID,
                              transaction.productType == .nonConsumable,
                              transaction.revocationDate == nil else { self.proResult = "error"; return }
                        await self.refreshEntitlement()
                        if self.proEntitled { await transaction.finish() }
                        self.proResult = self.proEntitled ? "success" : "error"
                    case .userCancelled: self.proResult = "cancelled"
                    case .pending: self.proResult = "pending"
                    @unknown default: self.proResult = "error"
                    }
                }
            } catch { self.proResult = "error" }
        }
    }
    deinit { proUpdates?.cancel() }

    private var saveURL: URL? {
        FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask)
            .first?.appendingPathComponent("DogPuzzleWorld/Progress.json")
    }
    private var saveData: Data? {
        guard let url = saveURL, let data = try? Data(contentsOf: url), isSave(data) else { return nil }
        return data
    }

    override func viewDidLoad() {
        super.viewDidLoad()
        view.backgroundColor = UIColor(red: 1.0, green: 0.976, blue: 0.929, alpha: 1)
        let configuration = WKWebViewConfiguration()
        configuration.setURLSchemeHandler(LocalGameScheme(), forURLScheme: "dogpuzzle")
        relay.target = self
        configuration.userContentController.add(relay, name: "dogPuzzle")
        let encoded = saveData?.base64EncodedString() ?? ""
        let script = """
        window.DOG_NATIVE = { saveBase64: "\(encoded)" };
        """
        configuration.userContentController.addUserScript(
            WKUserScript(source: script, injectionTime: .atDocumentStart, forMainFrameOnly: true)
        )
        webView = WKWebView(frame: .zero, configuration: configuration)
        webView.translatesAutoresizingMaskIntoConstraints = false
        webView.isOpaque = false
        webView.scrollView.contentInsetAdjustmentBehavior = .never
        webView.navigationDelegate = self
        webView.uiDelegate = self
        view.addSubview(webView)
        let safe = view.safeAreaLayoutGuide
        NSLayoutConstraint.activate([
            webView.topAnchor.constraint(equalTo: safe.topAnchor),
            webView.bottomAnchor.constraint(equalTo: safe.bottomAnchor),
            webView.leadingAnchor.constraint(equalTo: safe.leadingAnchor),
            webView.trailingAnchor.constraint(equalTo: safe.trailingAnchor)
        ])
        beginProUpdates()
        loadGame()
        NotificationCenter.default.addObserver(self, selector: #selector(background),
            name: UIApplication.willResignActiveNotification, object: nil)
        NotificationCenter.default.addObserver(self, selector: #selector(foreground),
            name: UIApplication.didBecomeActiveNotification, object: nil)
        NotificationCenter.default.addObserver(self, selector: #selector(audioInterrupted),
            name: AVAudioSession.interruptionNotification, object: nil)
    }

    private func loadGame() {
        guard let url = URL(string: "dogpuzzle://game/index.html") else { return }
        webView.load(URLRequest(url: url))
    }

    override var preferredStatusBarStyle: UIStatusBarStyle { .darkContent }

    @objc private func background() {
        evaluate("window.dogNativeLifecycle?.(false)")
    }
    @objc private func foreground() {
        evaluate("window.dogNativeLifecycle?.(true)")
        runProAction("proEntitlement")
    }
    @objc private func audioInterrupted(_ notification: Notification) {
        guard let raw = notification.userInfo?[AVAudioSessionInterruptionTypeKey] as? UInt,
              let kind = AVAudioSession.InterruptionType(rawValue: raw) else { return }
        if kind == .began { evaluate("window.dogNativeLifecycle?.(false)") }
        else if UIApplication.shared.applicationState == .active {
            evaluate("window.dogNativeLifecycle?.(true)")
        }
    }

    func webViewWebContentProcessDidTerminate(_ webView: WKWebView) {
        let encoded = saveData?.base64EncodedString() ?? ""
        let controller = webView.configuration.userContentController
        controller.removeAllUserScripts()
        controller.addUserScript(WKUserScript(source: "window.DOG_NATIVE = { saveBase64: '\(encoded)' };",
            injectionTime: .atDocumentStart, forMainFrameOnly: true))
        loadGame()
    }

    func webView(_ webView: WKWebView, decidePolicyFor action: WKNavigationAction,
                 decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
        guard let url = action.request.url else { decisionHandler(.cancel); return }
        if url.scheme == "dogpuzzle", url.host == "game", action.targetFrame?.isMainFrame != false {
            decisionHandler(.allow)
            return
        }
        if action.navigationType == .linkActivated, (url.scheme == "https" || url.absoluteString == "mailto:signlink.support@gmail.com") {
            UIApplication.shared.open(url)
        }
        decisionHandler(.cancel)
    }

    // JavaScript confirm drives the game's restart control.
    func webView(_ webView: WKWebView, runJavaScriptConfirmPanelWithMessage message: String,
                 initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping (Bool) -> Void) {
        guard presentedViewController == nil else { completionHandler(false); return }
        let alert = UIAlertController(title: nil, message: message, preferredStyle: .alert)
        alert.addAction(UIAlertAction(title: NSLocalizedString("Cancel", comment: ""), style: .cancel) { _ in completionHandler(false) })
        alert.addAction(UIAlertAction(title: NSLocalizedString("OK", comment: ""), style: .default) { _ in completionHandler(true) })
        present(alert, animated: true)
    }

    func webView(_ webView: WKWebView, runJavaScriptAlertPanelWithMessage message: String,
                 initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping () -> Void) {
        guard presentedViewController == nil else { completionHandler(); return }
        let alert = UIAlertController(title: nil, message: message, preferredStyle: .alert)
        alert.addAction(UIAlertAction(title: NSLocalizedString("OK", comment: ""), style: .default) { _ in completionHandler() })
        present(alert, animated: true)
    }

    fileprivate func receive(_ body: Any) {
        guard let message = body as? [String: Any], let action = message["action"] as? String else { return }
        switch action {
        case "save":
            guard let data = payload(message), let url = saveURL else { return }
            do {
                try FileManager.default.createDirectory(at: url.deletingLastPathComponent(), withIntermediateDirectories: true)
                try data.write(to: url, options: .atomic)
            } catch { evaluate("window.dogNativeTransferError?.()") }
        case "haptic":
            let type = message["type"] as? String
            if type == "complete" || type == "invalid" {
                UINotificationFeedbackGenerator().notificationOccurred(type == "complete" ? .success : .warning)
            } else { UIImpactFeedbackGenerator(style: .light).impactOccurred() }
        case "share":
            guard let data = payload(message) else { return }
            share(data)
        case "shareApp":
            guard presentedViewController == nil,
                  let text = message["text"] as? String, !text.isEmpty,
                  text.utf8.count <= 1024,
                  let url = URL(string: "https://apps.apple.com/app/id6840310314") else { return }
            let sheet = UIActivityViewController(activityItems: [text, url], applicationActivities: nil)
            if let popover = sheet.popoverPresentationController {
                popover.sourceView = view
                popover.sourceRect = CGRect(x: view.bounds.midX, y: view.bounds.midY, width: 1, height: 1)
                popover.permittedArrowDirections = []
            }
            present(sheet, animated: true)
        case "proStatus", "proEntitlement", "proPurchase", "proRestore":
            runProAction(action)
        case "import":
            guard presentedViewController == nil else { return }
            let picker = UIDocumentPickerViewController(forOpeningContentTypes: [.json], asCopy: true)
            picker.delegate = self
            present(picker, animated: true)
        default: break
        }
    }

    private func payload(_ message: [String: Any]) -> Data? {
        guard let text = message["json"] as? String, let data = text.data(using: .utf8), isSave(data) else { return nil }
        return data
    }

    private func isSave(_ data: Data) -> Bool {
        guard data.count <= limit,
              let json = try? JSONSerialization.jsonObject(with: data) as? [String: Any] else { return false }
        return json["clears"] is [String: Any] && json["boards"] is [String: Any]
    }

    private func share(_ data: Data) {
        guard presentedViewController == nil else { return }
        let directory = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
        let url = directory.appendingPathComponent("DogPuzzleWorld-save.json")
        do {
            try FileManager.default.createDirectory(at: directory, withIntermediateDirectories: true)
            try data.write(to: url, options: .atomic)
        } catch { evaluate("window.dogNativeTransferError?.()"); return }
        let sheet = UIActivityViewController(activityItems: [url], applicationActivities: nil)
        sheet.popoverPresentationController?.sourceView = view
        sheet.completionWithItemsHandler = { _, _, _, _ in try? FileManager.default.removeItem(at: directory) }
        present(sheet, animated: true)
    }

    func documentPicker(_ controller: UIDocumentPickerViewController, didPickDocumentsAt urls: [URL]) {
        guard let url = urls.first, let handle = try? FileHandle(forReadingFrom: url) else {
            evaluate("window.dogNativeTransferError?.()"); return
        }
        defer { try? handle.close() }
        guard let data = try? handle.read(upToCount: limit + 1), isSave(data) else {
            evaluate("window.dogNativeTransferError?.()"); return
        }
        evaluate("window.dogNativeImport?.('\(data.base64EncodedString())')")
    }

    private func evaluate(_ script: String) { webView.evaluateJavaScript(script, completionHandler: nil) }
}
