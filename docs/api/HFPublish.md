# HFPublish — het dashboard voor de telefoon

> **Namen in de interface (UX-stap C, november 2026).** De app gebruikt sinds stap C andere woorden dan deze
> documentatie en de code: potje (pot), Automatisch sparen / vaste overboeking (vaste storting), overig (divers),
> vrij te besteden (besteedbaar nu), nog te besteden deze maand, minimaal op je betaalrekening
> (anti-rood), Nog overboeken (verrekenen met spaar), krijg ik terug (verrekenen per tag), banktransactie (bankregel).
> De volledige lijst staat in `docs/ux/begrippen-voorstel.md`, sectie "Doorgevoerd". Identifiers zijn niet hernoemd.

Maakt van de belangrijkste cijfers één los HTML-bestand dat je op een telefoon opent. Er is geen webserver: de
Mac-app zet het bestand in een map die synchroniseert (iCloud Drive of Google Drive) en op de telefoon open je
het met de app Bestanden of Drive.

Hangt af van `HFCore`, `HFInsight` en GRDB. Dit is de enige module die een andere module gebruikt: de pagina is
een weergave van dezelfde cijfers, dus alle getallen komen uit `Insight` en worden hier niet opnieuw berekend.
Geen AppKit, SwiftUI of WebKit; wegschrijven en de PDF doet de app (`Sources/HomeFinance/Publish/`).

```swift
import HFCore
import HFPublish

let snapshot = try appDatabase.read { db in try PhoneDashboard.make(db, today: .today()) }
let html = PhoneDashboard.html(snapshot, options: PublishOptions())
try Data(html.utf8).write(to: folder.appendingPathComponent("HomeFinance vandaag.html"))
```

## Momentopname

`PhoneDashboard.make(_ db: Database, today: Day, now: Date = Date(), options: PublishOptions = .init()) -> PhoneSnapshot`

`options` bepaalt welke eigenaren (`childOwners`) en welke spaarpot (`sharedPotId`) in de momentopname komen. De
app geeft de opties uit de instellingen mee.

| Veld | Inhoud | Bron in `Insight` |
|---|---|---|
| `today`, `generatedAt` | peildag en moment van maken | |
| `budget` | nil als het begrotingsjaar van `today` niet bestaat | |
| `budget.spendable`, `.spendableEndOfMonth` | besteedbaar nu en nog te besteden deze maand | `spendable` |
| `budget.borrowed` | tijdelijk geleend van spaar dat nog uitstaat (nul = niets) | `temporaryLoanOutstanding` |
| `budget.returning` | tags met "telt mee in nog te besteden" en wat er nog terugkomt (naam, bedrag) | `spendable.returningTags` |
| `budget.breakdown` | de rekensom onder het hoofdgetal, dezelfde als op het Dashboard (regels, verwachte posten, uitkomst) | `SpendableBreakdown(spendable)` |
| `budget.month` | `expenses` en `planExpenses` (beide negatief) en `percent` (nil zonder plan) | `dashboard` |
| `budget.fixedItems` | `paidCount`, `openCount`, `lateCount` en `late` (naam en planbedrag) | `fixedItemsStatus` |
| `budget.trend` | nog te besteden per maandeinde t/m vandaag; het laatste punt is gelijk aan `spendableEndOfMonth` | `spendableSeries` |
| `accounts` | naam, soort en saldo van de rekeningen die niet gearchiveerd zijn | `dashboard` |
| `potGroups` | per soort (`Reserveringen`, `Sparen`) het totaal en de potten | `potOverview` |
| `unallocated` | saldo op spaar zonder pot | `potOverview` |
| `openReimbursement` | nog over te boeken van spaar (positief) | `openReimbursements` |
| `childPots` | per gekozen eigenaar het totaal en de potten (leeg als het uit staat of niemand gekozen is) | `potOverview.byOwner` |
| `sharedPot` | de gekozen spaarpot: naam, saldo nu, `ahead` (over 3, 6 en 12 maanden: dag en verwachte stand), `until`, `monthly` en `steps` (zie hieronder) | `potForecast` |

- `childPots`: alleen eigenaren uit `options.childOwners`, op alfabet zoals in `potOverview`. Gearchiveerde potten
  met saldo nul staan er niet in; een eigenaar zonder potten valt weg. Potten zonder eigenaar of van een andere
  eigenaar (zoals een groep "Kids") komen er alleen op als de gebruiker die eigenaar kiest.
- `sharedPot`: de dag is dezelfde dag zoveel maanden later; bestaat die niet (31 januari + 1 maand), dan de
  laatste dag van die maand. De stand is `PotForecast.balance(on:)`, dus precies de vooruitblik bij de pot op de
  Mac (vaste stortingen, losse verwachtingen). Bestaat de pot niet meer, dan is `sharedPot` nil.
- `sharedPot.until`: vandaag plus `options.sharedPotMonths` maanden (standaard 36, begrensd op 12 … 120), op
  dezelfde manier als hierboven. Tot die dag rekent de vooruitblik.
- `sharedPot.monthly`: de verwachte stand over 1, 2, … maanden t/m `until` (dag en stand, zoals `ahead`).
- `sharedPot.steps`: elke dag van morgen t/m `until` waarop de verwachte stand verandert, met de stand aan het
  eind van die dag (meer mutaties op één dag worden één stap). `sharedPot.balance(on:today:)` geeft daarmee
  voor elke dag van `today` t/m `until` precies `PotForecast.balance(on:)`, dus hetzelfde als "Stand op …" bij
  de pot op de Mac; buiten die dagen nil.

- Gearchiveerde potten met saldo nul staan niet in de lijst; het totaal van de groep is dat van `Insight`.
- `percent` is afgerond op hele procenten en kan boven de 100 komen.
- `snapshot.hasSameNumbers(as:)` vergelijkt alles behalve `generatedAt`. De app gebruikt dit om geen nieuw
  bestand te schrijven als er niets veranderd is.

## Pagina

`PhoneDashboard.html(_ snapshot:, options: PublishOptions = .init(), timeZone: TimeZone = .current) -> String`

Eén volledig HTML-document voor een telefoon:

- UTF-8, `<meta name="viewport">`, alle opmaak in één `<style>`-blok.
- **Geen externe bronnen** (geen lettertypen, afbeeldingen, links of CDN's) en geen JavaScript, op één klein
  ingebouwd script na: het datumveld bij de gezamenlijke spaarpot (zie hieronder). De voorvertoning van de app
  Bestanden op de iPhone voert geen scripts uit; de pagina moet daar gewoon werken, en dat doet hij.
- Grafieken zijn inline SVG, in Swift gemaakt: een vlakgrafiek voor het verloop en een dunne balk voor de maand.
- Licht en donker via `prefers-color-scheme`; systeemlettertype.
- Bovenaan "HomeFinance" en "Bijgewerkt op 15 mrt 2027 om 14:03". Zonder scripts kan de pagina niet zelf melden
  dat hij oud is; daarom staat de datum duidelijk bovenaan.
- Volgorde: "Nog te besteden deze maand" (groot, zoals op het Dashboard van de Mac), daaronder dezelfde korte
  rekensom als op het Dashboard (`budget.breakdown`): huidig saldo betaalrekening, − minimaal op de rekening,
  − tijdelijk geleend van spaar (als er iets uitstaat), + komt nog terug (als een tag meetelt, met de tags
  eronder), + nog verwacht deze maand (een `<details>` die uitklapt in inkomsten en uitgaven per post, met
  "(te laat)" en de regel "Nog over te boeken met spaar"; werkt zonder script) en = nog te besteden deze maand.
  Geen "Vrij te besteden" (afspraak 23 november 2026). Dan per kind een kaart met de potjes; de
  gezamenlijke spaarpot met "Over 3/6/12 maanden" en de maand eronder, een eigen datum en de stand per maand; uitgaven van de maand tegen plan, vaste
  posten, verloop ("Nog te besteden per maand"), rekeningen, potten.
- Eén accentkleur. Rood alleen voor posten die te laat zijn en voor een negatief bedrag bij nog te besteden.
- Bedragen via `Money.formatted()`, maanden via `Day.monthNames` en `Day.monthNamesShort`.
- Alle tekst van de gebruiker (namen van rekeningen, posten en potten) gaat door `PhoneDashboard.escape`.
- Bestaat het begrotingsjaar niet, dan staat er "Er is nog geen begroting voor <jaar>." met wat je moet doen;
  rekeningen en potten staan er dan nog wel.
- Dezelfde momentopname, opties en tijdzone geven exact dezelfde tekst.

### Eigen datum bij de gezamenlijke spaarpot

- "Stand op een eigen datum": een native datumveld (`<input type="date">`) met `min` = vandaag en `max` =
  `until`. Het staat in de HTML met `hidden`; het script haalt dat weg. Zonder scripts is er dus geen veld dat
  niets doet.
- Het script (een paar regels, direct onder het veld) krijgt de gegevens als letterlijke waarden: `from`
  (vandaag), `until`, `start` (saldo nu) en `steps` (dag en al opgemaakt bedrag per stap). Het neemt de laatste
  stap op of vóór de gekozen dag, net als `balance(on:today:)`; het rekent niet zelf met bedragen.
- Geen datum: "Kies een datum tot en met 15 mrt 2030." Een datum vóór vandaag: "Die datum is al voorbij. Kies
  een datum vanaf …". Na `until`: "Zo ver kijkt deze pagina niet vooruit. Kies een datum tot en met …".
- "Stand per maand": een ingeklapte lijst (`<details>`) met `monthly`. Werkt zonder script, dus ook in de
  voorvertoning van Bestanden en in de PDF (daar ingeklapt).
- Tekst in het script gaat door `PhoneDashboard.jsString` (`<` wordt `\u003c`, zodat er nooit `</script>`
  in kan staan).

## Opties en instellingen

`PublishOptions` (Codable, standaard alles aan): `showFixedItems`, `showTrend`, `showAccounts`, `showPots`,
`showChildPots` met `childOwners` (eigenaren zoals bij de pot ingevuld; standaard leeg) en `showSharedPot` met
`sharedPotId` (standaard nil) en `sharedPotMonths` (hoeveel maanden vooruit, standaard 36; `sharedPotMonthsClamped`
begrenst op `sharedPotMonthRange` = 12 … 120). De potjes en de spaarpot staan er pas op als er eigenaren of een pot gekozen zijn
(`includesChildPots`, `includesSharedPot`). Nog te besteden met de rekensom en de uitgaven van de maand staan er
altijd op. Ontbrekende sleutels bij het lezen betekenen "aan", geen eigenaren, geen pot en 36 maanden.

`PublishSettings` staat in de tabel `setting` onder `publish.*`:

| Veld | Sleutel | Standaard |
|---|---|---|
| `enabled` | `publish.enabled` | uit: de gebruiker zet dit zelf aan |
| `folderPath` (`folderURL`) | `publish.folderPath` | geen map |
| `options` | `publish.options` (JSON) | alles aan |
| `lastPublishedAt` | `publish.lastPublishedAt` | nil |
| `lastError` | `publish.lastError` | nil |

- `PublishSettings.load(db)` en `settings.save(db)`. `save` bewaart alleen de keuzes (aan/uit, map, opties).
- `PublishSettings.recordSuccess(db, at:)` bewaart het moment en wist de fout.
- `PublishSettings.recordFailure(db, message:)` bewaart de melding en schrijft niets als dezelfde melding er al
  staat. Dat voorkomt een kring: elke schrijfactie in de database plant in de app een nieuwe versie in.

## Instellingen › Telefoon

Kaart "Voor het gezin": schakelaar "Potjes van de kinderen" met een vinkje per eigenaar (alle eigenaren die bij
een pot zijn ingevuld, plus eerder gekozen eigenaren die niet meer bestaan, zodat je ze kunt uitzetten), en
schakelaar "Gezamenlijke spaarpot met vooruitblik" met een keuzelijst van de potten (niet gearchiveerd, op
alfabet; met de eigenaar tussen haakjes omdat potten van verschillende kinderen vaak hetzelfde heten), en een
teller "Eigen datum kiezen tot 36 maanden vooruit" (12 … 120, per 6).

## Voorbeeld met voorbeelddata

`HomeFinance --snapshot <map>` schrijft naast de schermen ook `telefoon.html` (`--only telefoon` voor alleen die
pagina), met alle onderdelen aan: de eigenaren uit de voorbeelddata die met "Kind" beginnen en als spaarpot de
eerste spaarpot zonder eigenaar. De voorbeelddata heeft geen vaste stortingen, dus de vooruitblik is daar vlak.

## Wat de app ermee doet

`Sources/HomeFinance/Publish/PublishSupport.swift`:

- `schedule(model)` na elke wijziging in de database: tien seconden na de laatste wijziging wordt er buiten de
  hoofdthread gelezen en geschreven. Alleen als het aan staat en niet met voorbeelddata.
- `publishOnQuit(model)` (async) bij afsluiten, vanuit het afsluitvenster (`QuitCoordinator`); blokkeert de hoofdthread niet.
- `publish(model, force:)` voor de knop "Nu bijwerken"; `preview(model)` schrijft naar een tijdelijke map en
  opent de pagina in de browser (werkt ook met voorbeelddata).
- Twee bestanden in de gekozen map: `HomeFinance vandaag.html` en `HomeFinance vandaag.pdf`. Elk bestand komt
  eerst onder een tijdelijke naam (beginnend met een punt) in dezelfde map en vervangt dan in één stap het oude.
- De PDF is dezelfde pagina, getekend op 390 punten breed met een `WKWebView` buiten beeld
  (`PhonePDFRenderer`): één lange pagina, lichte weergave. Mislukt de PDF, dan wordt het HTML-bestand toch
  bijgewerkt en staat dat bij de laatste fout.
- Bestaat de map boven de gekozen map niet (cloudschijf uit), dan wordt er niets aangemaakt. Fouten geven geen
  melding in beeld; de laatste fout staat bij Instellingen › Telefoon.
- `SecondBackupSupport` (zelfde bestand) regelt de tweede back-upmap: sleutel `backup.secondFolderPath`.

## Niet getest op een echte telefoon

De pagina is bekeken in WebKit op de Mac op 390 punten breed (en met de gezinsonderdelen en het datumveld op
375), licht en donker, en de PDF is nagekeken. Of het datumveld op de iPhone werkt, hangt af van hoe de pagina
geopend wordt: de voorvertoning van Bestanden voert (voor zover bekend) geen scripts uit, en dan staat alleen
de stand per maand er. Hoe de
app Bestanden en de app Google Drive op een iPhone de bestanden tonen, is niet gecontroleerd.
