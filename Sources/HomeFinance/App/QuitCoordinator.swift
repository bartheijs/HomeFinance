import AppKit
import SwiftUI
import os

/// Wat er bij afsluiten nog moet gebeuren. Leeg: de app sluit direct.
struct QuitWork: Equatable {
    /// Automatische back-up bij afsluiten staat aan.
    var backup = false
    /// Het telefoonoverzicht wordt bijgewerkt (staat aan en er is een map).
    var phone = false

    var isEmpty: Bool { !backup && !phone }

    /// De regels voor het afsluitvenster, alleen voor wat van toepassing is.
    var lines: [String] {
        var lines: [String] = []
        if backup { lines.append("back-up maken") }
        if phone { lines.append("telefoonoverzicht bijwerken") }
        return lines
    }
}

/// Regelt het afsluiten. Is er afsluitwerk, dan geeft `shouldTerminate` `.terminateLater`, toont een los venster
/// (ook als het hoofdvenster al dicht is) en doet het werk zonder de hoofdthread vast te houden. Daarna, of na de
/// veiligheidstime-out, sluit de app alsnog.
@MainActor
final class QuitCoordinator {
    static let shared = QuitCoordinator()

    /// Hierna sluit de app hoe dan ook, ook als het werk nog loopt.
    static let safetyTimeout: Duration = .seconds(30)
    /// Stappen van het afsluiten in de systeemlog (categorie "afsluiten"), om vastlopers terug te vinden.
    nonisolated static let log = Logger(subsystem: "nl.homefinance.app", category: "afsluiten")

    private var isQuitting = false
    private var didReply = false
    private var panel: NSPanel?

    func shouldTerminate(model: AppModel?) -> NSApplication.TerminateReply {
        // Een tweede Cmd-Q tijdens het afsluiten start niets opnieuw; het lopende afsluiten gaat gewoon door.
        if isQuitting { return .terminateCancel }
        guard let model else { return .terminateNow }
        let work = model.quitWork
        guard !work.isEmpty else { return .terminateNow }

        isQuitting = true
        Self.log.notice("afsluiten: back-up \(work.backup, privacy: .public), telefoonoverzicht \(work.phone, privacy: .public)")
        showPanel(lines: work.lines)
        Task { @MainActor in
            await model.runQuitWork(work)
            self.finish()
        }
        Task { @MainActor in
            try? await Task.sleep(for: Self.safetyTimeout)
            if !self.didReply { Self.log.error("afsluiten: veiligheidstime-out bereikt") }
            self.finish()
        }
        return .terminateLater
    }

    private func finish() {
        guard !didReply else { return }
        didReply = true
        Self.log.notice("afsluiten: klaar")
        panel?.orderOut(nil)
        NSApp.reply(toApplicationShouldTerminate: true)
    }

    private func showPanel(lines: [String]) {
        let panel = NSPanel(contentRect: .zero, styleMask: [.titled, .fullSizeContentView],
                            backing: .buffered, defer: false)
        panel.title = "HomeFinance"
        panel.titleVisibility = .hidden
        panel.titlebarAppearsTransparent = true
        panel.isMovableByWindowBackground = true
        panel.isReleasedWhenClosed = false
        panel.hidesOnDeactivate = false
        panel.level = .floating
        // Geen knoppen: ook de (uitgeschakelde) vensterknoppen niet tonen.
        for button in [NSWindow.ButtonType.closeButton, .miniaturizeButton, .zoomButton] {
            panel.standardWindowButton(button)?.isHidden = true
        }
        let host = NSHostingController(rootView: QuitView(lines: lines))
        // De onzichtbare titelbalk geen eigen ruimte laten innemen; anders komt er een lege strook in het venster.
        host.safeAreaRegions = []
        panel.contentViewController = host
        panel.center()
        panel.orderFrontRegardless()
        self.panel = panel
    }
}

/// De inhoud van het afsluitvenster: alleen tekst en een draaiende indicator, geen knoppen.
struct QuitView: View {
    let lines: [String]

    var body: some View {
        HStack(alignment: .top, spacing: 16) {
            ProgressView()
                .controlSize(.regular)
                .padding(.top, 2)
            VStack(alignment: .leading, spacing: 6) {
                Text("App wordt afgesloten, maar eerst:")
                    .font(.headline)
                ForEach(lines, id: \.self) { line in
                    Text("•  \(line)")
                }
            }
            .fixedSize()
        }
        .padding(24)
    }
}
