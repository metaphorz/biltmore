// safari ADDRESS STEPS.json WIDTH HEIGHT OUTDIR [phone] : opens a page in the Mac's own Safari engine, off screen, runs the steps and saves pictures. Started by tools/safari.sh.
// "phone" makes the page believe in a touch screen of that size, so that it takes its light mode. Ends with 3 when Safari stops the page (mostly for its memory).
import Cocoa
import WebKit
let a = CommandLine.arguments, url = URL(string: a[1])!, steps = try! JSONSerialization.jsonObject(with: Data(contentsOf: URL(fileURLWithPath: a[2]))) as! [[String: Any]], W = Double(a[3])!, H = Double(a[4])!, out = a[5], phone = a.count > 6 && a[6] == "phone"
final class D: NSObject, WKScriptMessageHandler, WKNavigationDelegate {
  func userContentController(_ c: WKUserContentController, didReceive m: WKScriptMessage) { print("  [\(m.body)]"); fflush(stdout) }
  func webViewWebContentProcessDidTerminate(_ w: WKWebView) { print("  [SAFARI STOPPED THE PAGE]"); exit(3) }
}
let d = D(), app = NSApplication.shared; app.setActivationPolicy(.prohibited)
let cfg = WKWebViewConfiguration(); cfg.userContentController.add(d, name: "log"); cfg.preferences.inactiveSchedulingPolicy = .none; cfg.websiteDataStore = .nonPersistent()
func early(_ s: String) { cfg.userContentController.addUserScript(WKUserScript(source: s, injectionTime: .atDocumentStart, forMainFrameOnly: true)) }
early("(()=>{const s=k=>(...x)=>{try{webkit.messageHandlers.log.postMessage(k+': '+x.map(v=>v&&v.stack?v.message+' '+v.stack:String(v)).join(' ').slice(0,900))}catch{}};console.error=s('error');addEventListener('error',e=>s('page error')(e.error||e.message));addEventListener('unhandledrejection',e=>s('rejected')(e.reason))})()")
if phone { early("(()=>{const m=window.matchMedia.bind(window);window.matchMedia=q=>/pointer: *coarse/.test(q)?{matches:true,media:q,addEventListener(){},removeEventListener(){}}:m(q);for(const [k,v] of [['width',\(Int(W))],['height',\(Int(H))]])Object.defineProperty(screen,k,{get:()=>v});Object.defineProperty(navigator,'maxTouchPoints',{get:()=>5})})()") }
let win = NSWindow(contentRect: NSRect(x: -4000, y: 100, width: W, height: H), styleMask: .borderless, backing: .buffered, defer: false), v = WKWebView(frame: NSRect(x: 0, y: 0, width: W, height: H), configuration: cfg)
let sel = NSSelectorFromString("_setWindowOcclusionDetectionEnabled:"); if v.responds(to: sel) { typealias F = @convention(c) (AnyObject, Selector, Bool) -> Void; unsafeBitCast(v.method(for: sel), to: F.self)(v, sel, false) }
v.navigationDelegate = d; win.contentView = v; win.orderBack(nil); v.load(URLRequest(url: url))
@MainActor func go() async {
  for s in steps {
    if let w = s["wait"] as? Double { try? await Task.sleep(nanoseconds: UInt64(w * 1e9)) }
    if let j = s["js"] as? String { do { let r = try await v.callAsyncJavaScript(j, arguments: [:], in: nil, contentWorld: .page); print(s["say"] as? String ?? "js", r ?? "") } catch { print("JS FAILED", error) }; fflush(stdout) }
    if let n = s["shot"] as? String { do { let c = WKSnapshotConfiguration(); c.afterScreenUpdates = true; let i = try await v.takeSnapshot(configuration: c), b = NSBitmapImageRep(data: i.tiffRepresentation!)!; try b.representation(using: .jpeg, properties: [.compressionFactor: 0.88])!.write(to: URL(fileURLWithPath: "\(out)/\(n).jpg")) } catch { print("PICTURE FAILED", error) } }
  }
  exit(0)
}
Task { @MainActor in await go() }
DispatchQueue.main.asyncAfter(deadline: .now() + 100) { print("TIMED OUT"); exit(4) }
app.run()
