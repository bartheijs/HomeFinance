import Foundation
import GRDB
import HFCore
import Testing
@testable import HFInsight

/// Keuze A (29-11-2026): een kwartaal- of jaarinkomst telt in "nog te besteden deze maand" alleen in de maand
/// waarin hij verwacht wordt, met het volle bedrag; in de andere maanden niet (geen verdeling, geen doorschuiven).
/// Verzonnen: kinderbijslag € 300 per kwartaal (jan, apr, jul, okt); vakantiegeld € 1.200 per jaar (mei).
@Suite struct QuarterlyIncomeTests {
    let f: Fixture
    init() throws {
        f = try Fixture()
        try f.db.write { db in
            let y = try Int64.fetchOne(db, sql: "SELECT id FROM budgetYear WHERE year = 2027")!
            var k = BudgetItem(yearId: y, label: "Kinderbijslag", direction: .IN, planAmount: eur(300),
                               frequency: .kwartaal, expectedMonths: "1,4,7,10", expectedDay: 1, sortOrder: 90)
            try k.insert(db)
            var v = BudgetItem(yearId: y, label: "Vakantiegeld", direction: .IN, planAmount: eur(1200),
                               frequency: .jaar, expectedMonths: "5", expectedDay: 25, sortOrder: 91)
            try v.insert(db)
        }
    }

    private func spendable(_ day: String, _ db: AppDatabase? = nil) throws -> Spendable {
        try (db ?? f.db).read { try Insight.spendable($0, year: 2027, today: d(day)) }
    }

    private func expected(_ label: String, _ day: String) throws -> [ExpectedItem] {
        try spendable(day).expectedItems.filter { $0.label == label }
    }

    @Test func quarterlyIncomeCountsFullyInItsMonth() throws {
        // April: kinderbijslag verwacht en nog niet binnen, dus het volle bedrag, één keer.
        let k = try expected("Kinderbijslag", "2027-04-01")
        #expect(k.map(\.plan) == [eur(300)])
    }

    @Test func quarterlyIncomeDoesNotCountInOtherMonths() throws {
        // Februari, maart en november: geen verwachting, dus helemaal niet (ook geen deel).
        for day in ["2027-02-10", "2027-03-15", "2027-11-05"] {
            #expect(try expected("Kinderbijslag", day).isEmpty, "\(day)")
        }
    }

    @Test func yearlyIncomeCountsOnlyInItsMonth() throws {
        #expect(try expected("Vakantiegeld", "2027-05-10").map(\.plan) == [eur(1200)])
        for day in ["2027-03-15", "2027-04-30", "2027-06-01", "2027-12-20"] {
            #expect(try expected("Vakantiegeld", day).isEmpty, "\(day)")
        }
    }

    @Test func effectOnStillToSpend() throws {
        let plain = try Fixture()
        // Maart: geen van beide verwacht, dus nog te besteden gelijk aan zonder deze posten.
        #expect(try spendable("2027-03-15").spendableEndOfMonth
                == spendable("2027-03-15", plain.db).spendableEndOfMonth)
        // April: het volle bedrag van de kinderbijslag erbij.
        #expect(try spendable("2027-04-01").spendableEndOfMonth
                == spendable("2027-04-01", plain.db).spendableEndOfMonth + eur(300))
        // Mei: het volle vakantiegeld erbij.
        #expect(try spendable("2027-05-10").spendableEndOfMonth
                == spendable("2027-05-10", plain.db).spendableEndOfMonth + eur(1200))
        // Vrij te besteden (zonder verwachtingen) verandert nooit.
        #expect(try spendable("2027-04-01").spendable == spendable("2027-04-01", plain.db).spendable)
    }

    @Test func breakdownStillAddsUp() throws {
        for day in ["2027-03-15", "2027-04-01", "2027-05-10"] {
            let b = SpendableBreakdown(try spendable(day))
            #expect(b.addsUp, "\(day)")
            #expect(!b.expectedIncome.contains { $0.title.contains("delen") }, "\(day)")
        }
        let april = SpendableBreakdown(try spendable("2027-04-01"))
        #expect(april.expectedIncome.contains { $0.title == "Kinderbijslag" && $0.amount == eur(300) })
    }

    @Test func expensesUnchanged() throws {
        // Verzekering (uitgave per kwartaal) telt alleen in de maand dat hij komt, zoals altijd.
        #expect(try expected("Verzekering", "2027-03-15").isEmpty)
        #expect(try expected("Verzekering", "2027-04-01").map(\.plan) == [eur(-300)])
    }
}
