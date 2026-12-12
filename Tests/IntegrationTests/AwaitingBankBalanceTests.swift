import Testing
import Foundation
import GRDB
import HFCore
import HFBudget
import HFInsight

/// Saldocontrole na een import terwijl een afgevinkte verrekening met spaar nog op de bank wacht. Gebruikt de
/// echte weg (`createSavingsTransfer`, `markDone`, `attach`), zodat HFBudget en HFInsight het eens blijven.
///
/// Verzonnen situatie: Tandarts −120 en Bril −45 zijn van de betaalrekening (begin 3.000) betaald uit pot
/// Gezondheid. Op 3 maart 2027 is de verrekening van 165 van spaar naar betaal afgevinkt: de app boekt +165 op de
/// betaalrekening. Het bankbestand t/m 3 maart heeft die overboeking nog niet: eindsaldo 2.835.
@Suite struct AwaitingBankBalanceTests {
    let transferDay = Day(iso: "2027-03-03")!
    let bankDay = Day(iso: "2027-03-04")!

    private struct Setup {
        let db: AppDatabase
        let checking: Int64, savings: Int64
        let transferId: Int64
    }

    private func setUp() throws -> Setup {
        let db = try AppDatabase.inMemory()
        return try db.write { d in
            var year = BudgetYear(year: 2027); try year.insert(d)
            var checking = Account(name: "Betaalrekening", iban: "NL00TEST0000000001", kind: .betaal,
                                   openingBalance: Money(cents: 300_000), openingDate: Day(iso: "2027-01-01")!)
            try checking.insert(d)
            var savings = Account(name: "Spaarrekening", iban: "NL00TEST0000000002", kind: .spaar,
                                  openingBalance: Money(cents: 100_000), openingDate: Day(iso: "2027-01-01")!)
            try savings.insert(d)
            var pot = Pot(accountId: savings.id!, name: "Gezondheid", kind: .reservering)
            try pot.insert(d)
            var ids: [Int64] = []
            for (amount, label, day) in [(-12_000, "Tandarts", "2027-02-26"), (-4_500, "Bril", "2027-03-01")] {
                var e = Entry(accountId: checking.id!, day: Day(iso: day)!, amount: Money(cents: Int64(amount)),
                              label: label, potId: pot.id, reimburse: true)
                try e.insert(d); ids.append(e.id!)
            }
            let transfer = try SavingsTransferService.createSavingsTransfer(d, entryIds: ids, day: transferDay)
            try SavingsTransferService.markDone(d, savingsTransferId: transfer.id!, on: transferDay)
            return Setup(db: db, checking: checking.id!, savings: savings.id!, transferId: transfer.id!)
        }
    }

    /// Een verwerkt bankbestand van de betaalrekening t/m `lastDay` met dit eindsaldo.
    @discardableResult
    private func importBatch(_ s: Setup, lastDay: Day, closingCents: Int64, importedAt: Date = Date()) throws -> Int64 {
        try s.db.write { d in
            var batch = ImportBatch(accountId: s.checking, fileName: "test.csv", importedAt: importedAt,
                                    lastDay: lastDay, closingBalance: Money(cents: closingCents))
            try batch.insert(d)
            return batch.id!
        }
    }

    private func balanceItems(_ s: Setup, today: Day) throws -> [AttentionItem] {
        try s.db.read { try Insight.dashboard($0, today: today) }.attention.filter {
            if case .importBalanceDiffers = $0 { return true }; return false
        }
    }

    private func checkingRows(_ s: Setup) throws -> [EntryRow] {
        try s.db.read { try Insight.recentEntries($0, limit: 50) }.filter { $0.accountId == s.checking }
    }

    @Test func explainedDifferenceGivesNoWarning() throws {
        let s = try setUp()
        try importBatch(s, lastDay: transferDay, closingCents: 283_500)
        // Volgens de app 3.000 (inclusief de afgevinkte +165), volgens de bank 2.835: volledig verklaard.
        #expect(try s.db.read { try Insight.balance($0, accountId: s.checking, on: self.transferDay) } == Money(cents: 300_000))
        #expect(try s.db.read { try Insight.awaitingBank($0, accountId: s.checking, through: self.transferDay) }
                == Money(cents: 16_500))
        #expect(try balanceItems(s, today: transferDay).isEmpty)
        // De boeking zegt waarom hij er al staat.
        let booking = try #require(try checkingRows(s).first { $0.isSettlementBooking })
        #expect(booking.awaitsBank)
        #expect(booking.amount == Money(cents: 16_500))
        // De importcontrole is het ermee eens, maar legt nog geen afstemming vast.
        let batchId = try #require(try s.db.read { try Int64.fetchOne($0, sql: "SELECT MAX(id) FROM importBatch") })
        let check = try s.db.read { try BalanceService.importCheck($0, batchId: batchId) }
        #expect(check.awaitingBank == Money(cents: 16_500))
        #expect(check.balanceMatches == true)
        #expect(try s.db.write { try BalanceService.autoReconcile($0, batchId: batchId) } == nil)
    }

    @Test func partlyExplainedShowsOnlyTheRest() throws {
        let s = try setUp()
        try importBatch(s, lastDay: transferDay, closingCents: 283_000)  // 5 euro minder dan verklaard
        let items = try balanceItems(s, today: transferDay)
        #expect(items.count == 1)
        let item = try #require(items.first)
        #expect(item == .importBalanceDiffers(accountId: s.checking, accountName: "Betaalrekening",
                                              bank: Money(cents: 283_000), app: Money(cents: 300_000),
                                              day: transferDay, awaitingBank: Money(cents: 16_500)))
        #expect(item.unexplainedDifference == Money(cents: 500))
        #expect(item.message.contains("Onverklaard verschil: +€ 5,00"))
        let batchId = try #require(try s.db.read { try Int64.fetchOne($0, sql: "SELECT MAX(id) FROM importBatch") })
        let check = try s.db.read { try BalanceService.importCheck($0, batchId: batchId) }
        #expect(check.balanceMatches == false)
        #expect(check.difference == Money(cents: 500))
    }

    @Test func afterAttachNoExtraBookingAndNoWarning() throws {
        let s = try setUp()
        try importBatch(s, lastDay: transferDay, closingCents: 283_500,
                        importedAt: Date(timeIntervalSince1970: 1_000))
        let entriesBefore = try s.db.read { try Entry.fetchCount($0) }
        // Het volgende bankbestand bevat de echte overboeking; de import hangt hem aan de boeking.
        let bankId = try s.db.write { d -> Int64 in
            var b = BankTransaction(accountId: s.checking, day: bankDay, amount: Money(cents: 16_500),
                                    counterpartyName: "Eigen rekening Test", fingerprint: "fp-betaal")
            try b.insert(d)
            try SavingsTransferService.attach(d, savingsTransferId: s.transferId, bankTransactionId: b.id!)
            return b.id!
        }
        let batchId = try importBatch(s, lastDay: bankDay, closingCents: 300_000,
                                      importedAt: Date(timeIntervalSince1970: 2_000))
        #expect(try s.db.read { try Entry.fetchCount($0) } == entriesBefore)
        #expect(try s.db.read { try Insight.awaitingBank($0, accountId: s.checking, through: self.bankDay) } == .zero)
        #expect(try balanceItems(s, today: bankDay).isEmpty)
        let booking = try #require(try checkingRows(s).first { $0.isSettlementBooking })
        #expect(booking.bankTransactionId == bankId)
        #expect(!booking.awaitsBank)
        // Nu legt de app de afstemming wel vast, zonder verschil.
        let check = try s.db.read { try BalanceService.importCheck($0, batchId: batchId) }
        #expect(check.awaitingBank == .zero)
        #expect(check.balanceMatches == true)
        let created = try s.db.write { try BalanceService.autoReconcileAll($0, accountId: s.checking) }
        #expect(!created.isEmpty)
        #expect(created.allSatisfy { $0.difference.isZero })
    }

    @Test func unconfirmedWarningAfterFiveDaysStays() throws {
        let s = try setUp()
        try importBatch(s, lastDay: transferDay, closingCents: 283_500)
        let late = transferDay.adding(days: Insight.settlementConfirmationDays)
        let items = try s.db.read { try Insight.dashboard($0, today: late) }.attention
        #expect(items.contains(.unconfirmedSettlement(amount: Money(cents: 16_500), day: transferDay)))
        #expect(!items.contains { if case .importBalanceDiffers = $0 { return true }; return false })
    }

    @Test func messageWithoutAwaitingIsUnchanged() {
        let item = AttentionItem.importBalanceDiffers(accountId: 1, accountName: "Betaalrekening",
                                                      bank: Money(cents: 100), app: Money(cents: 200),
                                                      day: Day(iso: "2027-03-03")!)
        #expect(item.message == "Betaalrekening: saldo volgens de bank op 03-03-2027 is € 1,00, volgens de app € 2,00.")
    }
}
