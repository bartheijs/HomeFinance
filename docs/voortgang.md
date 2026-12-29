# Voortgang en openstaand werk

*Bijgewerkt op 21 november 2026. Dit bestand is het overdrachtspunt voor de volgende werksessie.*

## UX-ronde (vanaf 21 november 2026)

Strikt gescheiden van de werkende versie: alles op de tak **`ux-ronde`**, de stand daarvóór heeft de markering
`voor-ux-ronde`. Pas na de test van de gebruiker wordt er samengevoegd. **Samengevoegd in `main` op 22 november 2026** (fast-forward, na
akkoord van de gebruiker; geïnstalleerde versie `7e948a2`). Onderzoek en voorstellen: `docs/ux/`
(`begrippen-voorstel.md`, `journeys-review.md`). Geen rekenregel, geen migratie; na elke stap een testronde,
en de kerncijfers met voorbeelddata moeten gelijk blijven aan die van `voor-ux-ronde`.

### Stap A: kleine, direct merkbare verbeteringen (gebouwd, nog niet getest door de gebruiker)

| Commit | Wat de gebruiker ziet | Top 10 |
|---|---|---|
| `967cf70` A1 | Dashboard: onder "Nog te besteden deze maand" één zin over de opbouw ("Nu staat er € … op je betaalrekening; er komt nog € … binnen (o.a. Salaris, verwacht 25 jun) en gaat nog € … af. € … laat je staan als buffer."). Een waarschuwing met knop Boeken zolang er banktransacties op de betaalrekening wachten. Met voorbeelddata start de app op het Dashboard. | #10 |
| `7ed9315` A2 | Maandgrid: vaste legenda van één regel onder het grid (Klopt / Wijkt af (± € X) / Nog verwacht / Te laat / Afgevinkt), boven het grid "Juni: 5 van 15 voldaan · 3 te laat". Het celvenster zegt de status in die woorden; bij "Te laat" een hint als er een wachtende banktransactie lijkt te passen, met een knop die Nakijken op die transactie opent. | #9 |
| `df54ae2` A3 | Nakijken en Transacties: achter de post "uit potje X" of "voorgeschoten (Tanken)". In het detail van een boeking in Transacties één regel "Nog over te boeken: € …" of "Nog terug te krijgen: € …" met een knop naar de plek waar je het rechtzet. | #7 |

Techniek: de zin, de teller, de hint en de voortgangsregel komen uit `HFInsight` (`SpendableExplanation`,
`FixedItemsOverview.summaryLine`, `Insight.waitingCandidates`, `Insight.entryProgress`, `Insight.linkLabels`),
met tests. Elke testronde GESLAAGD (zelftest 154 OK, 0 FOUT, beide venstermaten); kerncijfers voorbeelddata
gelijk aan `voor-ux-ronde` (peildag 21-11-2026).

Aandachtspunten voor de test door de gebruiker:
- De hint in het celvenster zoekt alleen in de wachtrij: in de voorbeeldmodus (die de laatste transacties
  "klaarzet om te importeren") verschijnt hij pas na het importeren van het voorbeeldbestand.
- De woorden "potje" en "voorgeschoten" staan nu alleen in de nieuwe labels; de rest van de app gebruikt nog
  "pot" en "verrekenen". De naamsronde (spoor 1) volgt apart.
- De voortgangsregel staat in het detail van Transacties, niet in Nakijken (daar is de boeking nog niet gedaan).
- Nog niet getest met een kopie van de eigen administratie en niet in de geïnstalleerde app.

### Stap B: de keten post ↔ vaste storting ↔ pot (gebouwd, nog niet getest door de gebruiker)

| Commit | Wat de gebruiker ziet | Top 10 |
|---|---|---|
| `0c8b80a` B1 | Maandgrid: de uitgeklapte opbouw van RESERVERINGEN toont de regels van de gekoppelde vaste storting (potje en bedrag, label "potje"), niet meer de RES-regels; de keuze heet "Toon opbouw van RESERVERINGEN". Jaar en posten: de opengeklapte post RESERVERINGEN toont die opbouw alleen-lezen met "Verdeling wijzigen bij Vaste stortingen"; de groep RES-regels heet "RES-regels (oude opbouw)" en toont haar som per maand. Lopen RES-regels en storting uit elkaar, dan staat er een waarschuwing (grid, begroting, vaste storting). | #5 |
| `55d39be` B2 | Een vak met de koppeling en een klik naar de andere kant: bij een potje "Krijgt € … per maand via vaste storting X (post Y)" (bij meer stortingen een lijstje), bij een vaste storting "Telt in je begroting als: post Y", bij een post (Jaar en posten, en het celvenster van het maandgrid) "Gaat via vaste storting X naar n potjes". | #4 |
| `f9832c7` B3 | Potten en sparen › **Nieuw jaarbedrag…**: naam, bedrag per jaar ("dat is € … per maand"), nieuw of bestaand potje, vaste storting (of een nieuwe), de post (volgt vanzelf, of nieuw/bestaand kiezen), en optioneel de rekening als verwachting in het potje. Vóór het opslaan de samenvatting "Er gaat elke maand € … naar potje X via vaste storting Y; je begroting rekent met € … op post Z. Let op: verhoog je overboeking bij de bank naar € …", plus de losse stappen. | #6 |

**Bevinding RES-regels (B1).** Nagegaan waar ze nog voor gebruikt worden:
- **Rekenen (kan niet zonder):** in HFInsight is het plan van RESERVERINGEN altijd de som van de RES-regels
  (`PlanSet`), ook als RESERVERINGEN aan een vaste storting hangt. Dat plan telt mee in het maandgrid (status en
  ruimte), "nog te besteden deze maand" (kerncijfer), rapport plan/werkelijk en de maandbalans. Het opgeslagen plan
  van de post zelf volgt wél de storting (`syncReserveTotal`/`syncLinkedPlans`); zonder koppeling is het de som van
  de RES-regels.
- Export naar Excel: kolom Plan van RESERVERINGEN = som van de RES-regels; de RES-regels staan als ingesprongen rijen.
- Jaar kopiëren: RES-regels gaan mee. Historie-import (Excel): RES-regels bepalen alleen het plan van RESERVERINGEN,
  worden zelf niet aangemaakt. CSV-export, spaardoelen, vooruitblik en potbedragen per maand: gebruiken de vaste
  stortingen, niet de RES-regels.
- Gevolg: RES-regels zijn inhoudelijk ongemoeid gelaten en blijven te wijzigen; B1 is alleen weergave. Het hulpje
  (B3) verhoogt de RES-regel van het potje mee als de post RESERVERINGEN is en er RES-regels zijn, zodat het grid
  meegaat. **Let op voor de eigen administratie:** als RES-regels en storting nu al uit elkaar lopen (bv. na het
  toevoegen van een potje aan de storting), rekent "nog te besteden" met de RES-regels. De app waarschuwt daar nu
  voor. Eén bron ook in het rekenen (plan = storting) is een rekenregelwijziging en vraagt een eigen besluit en een
  testronde op een kopie.

Techniek: zinnen en lijstjes uit HFInsight (`Chain.swift`: `Insight.chain`, `Insight.reserveBuildup`), het hulpje
in HFBudget (`AnnualAmountService`), met tests. Elke testronde GESLAAGD (zelftest 154 OK, 0 FOUT, beide
venstermaten); kerncijfers voorbeelddata gelijk aan die vóór stap B.

Aandachtspunten voor de test door de gebruiker:
- Niet doorgeklikt in de echte app: de knoppen in de keten (naar storting / naar post) en het hulpje zijn alleen
  gebouwd, getest met unittests, de zelftest en schermafdrukken van Jaar en posten en het lege hulpje.
- Met een kopie van de eigen administratie nagaan of er een waarschuwing "RES-regels en storting lopen uit elkaar"
  verschijnt; zo ja, dan weet je waarom "nog te besteden" anders is dan verwacht.
- Het hulpje rekent met het lopende jaar. Een nieuwe vaste storting krijgt de eerste betaalrekening als herkomst.

### Stap C: indeling en namen (gebouwd, nog niet getest door de gebruiker)

Vier commits, elk apart terug te draaien met `git revert <commit>`; de gebruiker kiest per begrip. Volledige lijst
oud → nieuw en wat bewust niet veranderd is: `docs/ux/begrippen-voorstel.md`, sectie "Doorgevoerd".

| Commit | Wat de gebruiker ziet | Top 10 |
|---|---|---|
| `1ae3c73` C1 | Zijbalk in groepen naar wat je komt doen: **Vandaag** (Dashboard), **Bijwerken** (Importeren en nakijken, Transacties), **Begroting** (Maandgrid, Posten), **Sparen** (Potten, Vaste stortingen, Verrekenen met spaar), **Inzicht** (Rapporten), Instellingen onderaan. Posten is een eigen scherm (was Instellingen › Jaar en posten, met jaar aanmaken en afsluiten); Vaste stortingen is een eigen scherm (was een knop op Potten); Regels is een tabblad van Instellingen. Alle "Naar …"-links wijzen naar de nieuwe plek. | #1 |
| `58df987` C2 | Botsingen weg: **banktransactie** (was bankregel), **Nog overboeken** (was Verrekenen met spaar; scherm, schakelaar en knoppen), **Voorgeschoten** met "nog terug te krijgen: € X" (was verrekenen bij een tag), overal **Tijdelijk geleend van spaar**. | — |
| `1e2025c` C3 | Nieuwe namen: potje, Automatisch sparen, overig, Telt in je begroting als, Hoort bij maand, Voortaan zo indelen, Indelen bij, Vrij te besteden, Nog over deze maand, Minimaal op je betaalrekening aan het eind van de maand, nog verwacht. Eén grijze uitlegzin op de eerste plek (Dashboard, Potjes, Automatisch sparen, Nog overboeken, Hoort bij maand, Voortaan zo indelen, Posten, Rapporten). Ook telefoonpagina, Excel-export, foutmeldingen, README en docs. | — |
| C4 | Controle met grep op achtergebleven oude woorden: één los "potten" (Potjes, beginstand) en de samenvatting van regels uit de Excel-historie ("overig"). De meldingen van de Excel-historie-import zeggen nog "pot": de eerste testronde van C4 faalde daarop (3 tests) en dat deel is teruggedraaid. Dit overzicht en de sectie "Doorgevoerd". | — |

Techniek: de zijbalk staat in één lijst (`SidebarGroup.all`) die de echte `NavigationSplitView` en de
snapshot-zijbalk allebei lezen. De zelftest controleert per groep de rijen, in SwiftUI en zoals AppKit ze echt
tekent (meetpunten `zijbalk-rij-…` en `zijbalk-kop-…`, alleen geteld waar een zichtbare rij met inhoud staat), in
de gewone en de kleinste venstermaat; aangetoond dat hij faalt bij een andere volgorde. De namen zijn alleen in
tekst veranderd (script dat alleen de tekst in string-literals aanpast, daarna met de hand nagelezen). Elke
testronde GESLAAGD (zelftest 189 OK, 0 FOUT, beide venstermaten; 604 tests); kerncijfers voorbeelddata gelijk aan
`3034290` (peildag 21-11-2026).

Aandachtspunten voor de test door de gebruiker:
- Niet getest met een kopie van de eigen administratie en niet in de geïnstalleerde app; alleen met voorbeelddata,
  de zelftest en schermafdrukken (Dashboard, Posten, Automatisch sparen).
- **Zijbalk:** controleer na het starten van de echte app dat de vijf groepen met hun regels zichtbaar zijn.
- Het scherm "Nog rechtzetten" was in stap C nog niet gebouwd; zie stap D.
- "Geleend uit andere potten" heet nu "In de min, gedekt door andere potjes" (ander begrip dan tijdelijk geleend).
- Opgeslagen omschrijvingen ("Verrekening spaar", notitie "Verrekening #id") en de sleutels van de kerncijfers zijn
  bewust niet veranderd.
- Teksten met een naam erin lezen soms stijf ("Automatisch sparen: Maandelijkse reserveringen"); oordeel per begrip.

Volgende stappen: zie stap D.

### Stap D: één plek om te boeken (lichte variant) en Nog rechtzetten (gebouwd, nog niet getest door de gebruiker)

De gebruiker begint vanuit Transacties, zoals in zijn bank-app. Daarom de lichte variant: Nakijken en Transacties
blijven allebei, maar zijn gelijk getrokken. Vier commits, elk apart terug te draaien met `git revert <commit>`
(D4 hangt aan D3 voor het venster "Het is binnen…" niet vast; terugdraaien in omgekeerde volgorde is het veiligst).

| Commit | Wat de gebruiker ziet | Top 10 |
|---|---|---|
| `d26823e` D1 | Nakijken en Transacties tonen bij wachtende banktransacties dezelfde voorstellen en dezelfde regel "Nog … na te kijken · … zeker" (voorbeelddata: beide 19 wachtend, 4 zeker; eerst 4 tegen 5). In het paneel van Transacties staat nu ook "Voortaan zo indelen" (standaard uit, met samenvatting en "Aanpassen…"); de knop Boek bewaart alleen een regel als het vinkje aan staat. De controle achteraf heet **gecontroleerd** / "nog niet gecontroleerd" (filter, knoppen, Dashboard-knop "Controleren", Excel-kolom). Niets weggehaald uit Transacties. | #3 |
| `0b1aeaf` D2 | Bij een bijschrijving die (bijna) het openstaande bedrag van een voorgeschoten tag is: in de lijst "Terug van Tanken?", in het paneel "Is dit je € … van Tanken terug?" met één knop (boekt als overig en legt de terugbetaling vast; in Nakijken met Maak ongedaan). Bij een eigen overboeking betaal ↔ spaar toont het paneel de andere helft ("+ € 250,00 op Spaarrekening, 11 jun · wacht nog op een plek") met "Bekijk". "Losse overboeking? Kies een potje" staat er nu ook bij een klein verschil met de vaste overboeking. Op beide plekken hetzelfde. | #8 |
| `1368b6a` D3 | Nieuw scherm **Voorgeschoten** (groep Bijwerken, met teller): per tag wat je nog terugkrijgt, de open boekingen, de laatste terugbetaling, "Het is binnen…" en "Toon in Transacties". De balk op Transacties blijft, met "Naar Voorgeschoten". | #2 deel 1 |
| `d59b28d` D4 | Nieuw scherm **Nog rechtzetten** (groep Vandaag, teller = aantal open blokken) in plaats van "Nog overboeken" in de zijbalk. Vier blokken met de volgende stap: Nog overboeken ("Maak € … over van spaar naar betaal" → afvinken bij Nog overboeken), Voorgeschoten ("Je krijgt nog € … terug (Tanken)" → Het is binnen…), Tijdelijk geleend van spaar ("Er staat nog € … uit" → de boekingen), Wacht op de bank (afgevinkt, nog niet in een bankbestand gezien). Het scherm Nog overboeken zelf blijft bestaan. | #2 deel 2 |

Techniek: de gedeelde bron is `WaitingProposals` (app, lijm tussen HFRules en HFBudget) met de indeling
`Insight.waitingGroup` en de regel `Insight.waitingCountsLine`; het vinkje is één view (`RuleConsentChoice`), de
extra herkenning één view (`WaitingExtras`, `LooseTransferOffer`). Terugbetaling herkennen en boeken:
`SettlementService.depositCandidates` en `bookAsDeposit` (zelfde grens van € 1,00 als `suggestDeposit`; gebruikt
`BookingService.book` en `settle`). Nog rechtzetten leest alleen uit HFInsight (`SettleUpData`). Met tests
(610). Elke testronde GESLAAGD; zelftest 190 → 191 → 199 → 211 OK, 0 FOUT, beide venstermaten; kerncijfers
voorbeelddata gelijk aan `9eed3dc` (peildag 21-11-2026). Nieuwe zelftestcontroles: gelijke aantallen en gelijke
extra herkenning op Nakijken en Transacties, vier blokken van Nog rechtzetten in beeld, teller klopt.

Aandachtspunten voor de test door de gebruiker:
- Niet getest met een kopie van de eigen administratie en niet in de geïnstalleerde app; alleen voorbeelddata,
  de zelftest, unittests en schermafdrukken (Nakijken, Voorgeschoten, Nog rechtzetten). De knoppen in de panelen
  (terugbetaling, Bekijk, Voortaan zo indelen in Transacties) zijn niet met de muis doorgeklikt.
- In de voorbeeldmodus op de echte datum past geen bijschrijving bij het openstaande Tanken-bedrag; "Terug van
  Tanken?" is wel te zien in de schermafdrukken (voorbeelddata van juni 2027) en getest in HFBudget.
- **Gedrag dat nu anders is in Transacties:** het voorstel bij een nieuwe transactie neemt de omschrijving en
  "tijdelijk geleend" over zoals Nakijken die voorstelt; "zeker" telt alleen nog als ook het bedrag klopt (een
  regel met een ander bedrag of een vaste overboeking met een ander bedrag is twijfel). Klikken op het voorstel
  boekt nog steeds zoals voorheen.
- Nog bewust verschillend: "Boek de zekere" in Transacties zet de boekingen op gecontroleerd, in Nakijken op
  "nog niet gecontroleerd". Gelijk trekken is een keuze van de gebruiker.
- Nog overboeken staat niet meer in de zijbalk; je komt er via Nog rechtzetten, de balk op Transacties en het
  Dashboard. Staat de app op Nog overboeken, dan is er in de zijbalk geen regel gemarkeerd.
- Terugdraaien van een terugbetaling die met één klik in **Transacties** is vastgelegd: rechtsklik op de
  bijschrijving › "Terugbetaling Tanken…" › "Eerder terugbetaald" › "Maak ongedaan"; de banktransactie blijft dan
  geboekt als overig. In Nakijken kan het direct met "Maak ongedaan" in de melding. Op Voorgeschoten staat
  "Het is binnen…" alleen als er iets openstaat; een knop naar de geschiedenis daar is een mogelijke aanvulling.

### Herstelronde 1: feedback uit de test (gebouwd, nog niet getest door de gebruiker)

De gebruiker testte de UX-versie in de echte app; zijn feedback staat in `docs/ux/feedback-test.md` (rode draad:
te veel tekst). Zes commits, elk apart terug te draaien met `git revert <commit>` (terugdraaien in omgekeerde
volgorde is het veiligst: 3 en 4 bouwen voort op de kaartjes van 1, 5 en 6 op de namen van 2).

| Commit | Wat de gebruiker ziet |
|---|---|
| `b0ab622` 1 | Dashboard: datumregel "zaterdag 21 november 2026", titel "Nog te besteden deze maand", geen grijze tekst en geen "Vrij te besteden". Daaronder de rekensom: huidig saldo betaalrekening − minimaal aan het eind van de maand (− tijdelijk geleend) (+ komt nog terug) + nog verwacht deze maand (uitklapbaar per post, inkomsten en uitgaven) = nog te besteden. Drie kaartjes: Periodieke transacties (x van y voldaan, te laat ook bij 0, nog verwacht, in en uit), Incidentele transacties (in, uit, drie grootste uitgaven), Huidig saldo (betaal, spaar, totaal; niet aanklikbaar). Aandacht ook voor: later dan normaal, spaardoel niet op koers, minimum niet gehaald, saldo na import sluit niet aan, laatste import > 14 dagen, grote uitgave op komst (niet-maandelijks, vanaf € 250). Knop Maandgrid weg. Telefoon: "Nog te besteden deze maand". |
| `cbfabe6` 2 | Zijbalk: Maandgrid onder Inzicht (na Rapporten); "Nog rechtzetten" heet Te doen; "Voorgeschoten" heet Tags: één scherm met per tag deze maand en dit jaar, "Nog terug te ontvangen: € …" en het beheer (tagbeheer uit Instellingen). Schakelaars "Krijg ik terug" en "Tel mee bij ‘nog te besteden’". Rapporten › Tags. "Voorgeschoten" is overal weg. |
| `f05e52a` 3 | Pagina Vaste posten (achter Periodieke transacties): geen maandgrid-link en geen info-icoon; bovenaan nog binnen te komen, nog af te gaan en het saldo; inkomsten en uitgaven apart, elk "Nog te komen" en "Verwerkt"; nooit € 0,00 (plan, werkelijk, of plan met "afgevinkt"); filter Alles / In / Uit. |
| `6efe9b4` 4 | Pagina Incidentele transacties: drie kaartjes (totalen, uitgaven per tag, 5 grootste uitgaven), daaronder alle transacties, te sorteren op datum en bedrag (op- en aflopend) en te filteren op Alles / In / Uit; geen links. |
| `67b4a18` 5 | Tags: knop "Het is binnen…" weg (ook in Te doen en Transacties). Nakijken en Transacties: "Is dit je € … van Tanken terug?" met de knop "Tag Tanken" (boekt als overig met de tag). |
| `0c74eee` 6 | Te doen: één kaartje Nog overboeken met per regel "Nog overmaken: € …" (Afvinken…) of grijs "Afgevinkt, wacht op de bank"; daarnaast alleen Terug te ontvangen en Tijdelijk geleend van spaar als er iets in staat; anders "Er is niets te doen.". Na vijf dagen de bestaande melding bij Aandacht (opent nu Te doen). |

**Bevinding punt 5 (terugbetaling taggen).** In de code (`Insight.settlementOverview`, en hetzelfde in
`SettlementService.open`) is openstaand = het startbedrag zolang dat niet verrekend is − de som van de boekingen
op een betaalrekening met de tag en zonder verrekening. Een bijschrijving met de tag telt dus af. Getest in
`RepaymentByTagTests`: met een startbedrag van € 20 en een bestaande verrekening (waarvan de storting geen tag
heeft) staat er € 110 open; een bijschrijving van € 110 met de tag brengt het op € 0,00, "komt nog terug" valt weg
en nog te besteden blijft gelijk (het geld staat nu op de rekening); een deel terug verlaagt het openstaande
bedrag; een al verrekend startbedrag telt niet mee. Geen rekenwijziging nodig, dus de knop is weg. Gevolgen om te
weten: de getagde terugbetaling blijft als "open boeking" in de telling van de tag staan (bedrag € 0,00 netto), er
komt geen regel meer in de geschiedenis van terugbetalingen, en een tag-rapport telt de bijschrijving mee in het
netto bedrag van de tag. De oude terugbetalingen en hun "Maak ongedaan" blijven bestaan.

Techniek: rekensom `SpendableBreakdown`, kaartjes en pagina's `IncidentalSummary`, `IncidentalMonth`,
`FixedItemsOverview` (extensies), extra `AttentionItem`s; alles in HFInsight met tests (621). Elke testronde
GESLAAGD (zelftest 211 → 205 OK, 0 FOUT, beide venstermaten: het tabblad Tags van Instellingen is weg);
kerncijfers voorbeelddata na elk deel gelijk aan die van `8ab97d5` (peildag 21-11-2026).

Aandachtspunten voor de test door de gebruiker:
- Alleen getest met voorbeelddata, de zelftest, unittests en schermafdrukken (Dashboard, Vaste posten,
  Incidentele transacties, Tags, Te doen). Niet met een kopie van de eigen administratie en niet geïnstalleerd.
- Meldingen bij Aandacht met eigen grenzen: laatste import ouder dan 14 dagen, grote uitgave vanaf € 250 en niet
  maandelijks. Te veel of te weinig? Dat zijn twee constanten in HFInsight.
- "Saldo na import sluit niet aan" verschijnt alleen als er op die rekening geen banktransacties meer wachten.
- Het kaartje Periodieke transacties toont bij In en Uit wat al geboekt is; de pagina erachter toont wat nog komt.
- De lege toestand van Te doen ("Er is niets te doen.") is niet in de voorbeelddata te zien (daar staat altijd iets).
- Op de telefoonpagina staat "Vrij te besteden" nog; dat was geen onderdeel van de feedback.

### Herstelronde 1b: wensen na de test (22 november 2026, gebouwd, nog niet getest door de gebruiker)

| Commit | Wat de gebruiker ziet |
|---|---|
| `0cba322` | Spaardoel met een marge (standaard 0,5 % van het doel, te kiezen bij het spaardoel: 0 / 0,5 / 1 / 2 %, voor alle potjes). Een klein tekort, zoals 4 cent per maand, geeft "op koers (binnen de marge)" en geen melding bij Aandacht. Alleen de status verandert. Bewaard in de tabel `setting` (`GoalMargin` in HFCore). |
| `b44242d` | Potjes › Verwachting toevoegen: "Elke maand" met "Tot en met" (bv. treinabonnement t/m juli). Eén losse verwachting per maand, samen in één blokje (zonder project: de omschrijving als project). |
| `efbe10d` | Potje opheffen (was Archiveer): met saldo kies je ander potje (de app verplaatst en heft op) of betaalrekening (drie stappen: overmaken, afschrijving op het potje boeken, opheffen). |

Elke testronde GESLAAGD (624 tests, zelftest 205 OK); kerncijfers met peildag 21-11-2026 gelijk.

Daarna, na de keuzes van de gebruiker (1: elke maand een deel; 2: Rapporten tijdelijk weg; 4: zoals geadviseerd):

| Commit | Wat de gebruiker ziet |
|---|---|
| `44b2f9d` | Rapporten staat niet meer in de zijbalk (Inzicht heeft alleen Maandgrid). Het scherm bestaat nog. |
| `f8738a5` | **Rekenregel:** een inkomst per kwartaal of jaar telt tussen twee uitbetalingen elke maand een deel mee in "nog te besteden deze maand": in maand k van g k/g van het bedrag (cumulatief, want nog te besteden gaat uit van het saldo). In de rekensom: "Kinderbijslag (1 van 3 delen, komt in jan)". Alleen inkomsten; besteedbaar nu blijft gelijk. **Teruggedraaid op 29-11-2026 (keuze A, zie onderaan).** |
| `52593b2` | **Migratie v11.** Potjes › vooruitblik: schakelaar "Reken met eerdere uitgaven" (gemiddelde van de afgelopen 12 hele maanden, korter bij een jong potje). Eenmalige uitgaven markeer je met rechtsklik bij Mutaties; uitgekomen verwachtingen (bv. het treinabonnement) tellen niet dubbel. Aandacht: "Potje … komt binnen een jaar onder nul". |

**Let op voor de testronde op een kopie:** `nogTeBestedenDezeMaand` veranderde bewust door `f8738a5` (met de
voorbeelddata op 21-11-2026: 14765.97 → 14952.63, één derde van de kinderbijslag). Op 29-11-2026 is die verdeling
teruggedraaid (keuze A, zie onderaan); daar staat de nieuwe verandering.

Afwijkend bedrag op een post (vraag van de gebruiker): het gedrag klopt al (voldaan, niet te laat, werkelijk bedrag
zichtbaar; plan ongewijzigd).

Niet doorgeklikt in de echte app: de schakelaar en de markering "eenmalig" bij een potje, het venster Opheffen en
"Elke maand" bij een verwachting (alleen tests, zelftest en bouwen).

## Terug naar de code van 16 november (21 november 2026)

- **Testvangnet (ronde 1)**: `scripts/testronde.sh`. De orchestrator draait het na elke wens op een kopie van de
  echte administratie. De basis met kerncijfers staat buiten de repo, bij de gebruiker lokaal in
  `~/Library/Application Support/HomeFinance/testronde/` (eerste basis: `basis-ronde1-5a8410b.json`; vanaf 6g: `basis-ronde11-6g.json`, met de tagvelden erbij).

- Na installatie van `16b21a1` werkte de app niet goed bij de gebruiker (lege zijbalk, startpagina zonder kop).
  Oorzaak niet gevonden. Op verzoek van de gebruiker is de **code teruggezet naar `9cba8b0`** (16 november),
  de versie waarin hij al zijn werk deed. De documentatie (deze voortgang, checklist, tijdlijn) blijft.
- Wat daarmee uit de code is gegaan en **opnieuw, één voor één** gebouwd wordt, elk met een testronde bij de
  gebruiker (echte app starten, niet alleen tests en snapshots):
  - uit `70cab3b` (20 november): schermfixes (smal venster, "Verrekenen met spaar" overal, leesbaarheid),
    voorbeelddata versie 2, telefoondashboard met "Nog te besteden deze maand", snapshot `--size`;
  - uit `16b21a1`: 6a, 6b, 6c (zie hieronder).
- Bewaard: de oude commits in de geschiedenis, en het onderbroken diagnosewerk op branch
  `wip/diagnose-zijbalk` (startoptie `--database`, logging).
- Let op: de gebruiker meldde dat ook de versie van 16 november soms dezelfde lege zijbalk toont. Na elke
  bouwronde dit expliciet laten controleren.

## Testvangnet, ronde 1 (21 november 2026, nog niet gecommit)

Twee gaten gedicht: de echte app werd nooit gestart, en niemand controleerde of een nieuwe versie met de echte
gegevens hetzelfde rekent. Uitleg voor de gebruiker staat in de README ("Een testronde na elke wijziging").

- **`scripts/testronde.sh --uit <map>`**: bouwt, draait `swift test`, start de echte app met voorbeelddata voor de
  zelftest en schrijft de kerncijfers. Eindigt met TOTAAL: GESLAAGD of NIET GESLAAGD.
- **Op een kopie** (alleen de orchestrator draait dit, nooit een bouwsessie):
  `scripts/testronde.sh --uit <nieuwe map> --database <kopie.sqlite> --basis <vorige map>/kerncijfers-kopie.json`.
  Het script werkt op eigen kopieën in de uitvoermap; het opgegeven bestand verandert niet. Verschillen met de
  basis staan per veld als `oud → nieuw` in `verschillen.txt`. De eerste keer zonder `--basis`: die ronde levert
  de basis.
- **Zelftest** (`--zelftest <log>`, `App/SelfTest.swift`): opent de echte `NavigationSplitView` (niet de
  snapshot-zijbalk), kiest elk scherm via `model.selection` en logt per controle OK/FOUT: zijbalk met 9 regels
  (in SwiftUI én als getekende rijen in AppKit, ook nog na de ronde), elk scherm binnen 5 s, geen
  `errorMessage`, geen fouten in `model.read`/`perform`. Harde limiet 90 s op een eigen thread.
  Aangetoond: met het Regels-scherm tijdelijk weggehaald faalt hij (exitcode 1, "FOUT scherm rules").
  Sinds ronde 17 (6k-3) ook per scherm, en per tabblad van Rapporten en Instellingen, in de gewone én de
  kleinste venstermaat (1100 × 700): kop zichtbaar met de titel op één regel (sinds ronde 18), scherm schuift
  niet horizontaal buiten beeld, zijbalk zichtbaar (meetpunten `scherm`, `scherm-ruimte`, `scherm-kop`,
  `scherm-titel`; Rapporten kiest zijn tabblad via `.selfTestTabRequests`).
- **Kerncijfers** (`--kerncijfers <json> [--dag]`, `Insight.keyFigures`): platte, gesorteerde lijst met saldo per
  rekening (en saldo volgens de app tegen het eindsaldo van de laatste import), saldo per pot, besteedbaar nu,
  nog te besteden deze maand, aantallen boekingen en banktransacties per status, open verrekeningen netto en
  afgevinkte posten per maand. 8 tests.
- **Gevonden bij het bouwen:** met een bestandspad op de opdrachtregel (zoals `--database <pad>`) opende de app
  géén venster: AppKit zag het pad als document om te openen. Bij testruns staat dat nu uit
  (`NSTreatUnknownArgumentsAsOpen`). Waarschijnlijk niet de oorzaak van de lege zijbalk bij de gebruiker (die start
  zonder opties), maar wel een verklaring voor vreemd gedrag bij eerder diagnosewerk met `--database`.
- Overgenomen van `wip/diagnose-zijbalk`: alleen het idee van `--database`/`--voorbeeld` (opnieuw geschreven,
  met weigering van de echte map). De `--log`/hartslag-diagnose is niet overgenomen.

## Stand op 20 november 2026

- De gebruiker draait sinds 8 november parallel met Excel. Bij de volgende import werkt hij
  `docs/checklist-volgende-import.md` af. De tijdlijn van de bouw staat in `docs/tijdlijn.html`.
- Alles wat in de tabel hieronder "klaar" heet, is gebouwd en gepusht t/m commit `20dcbfd`. Het werk van vandaag
  (hieronder) is nog niet gecommit.
- 464 tests in 82 suites, allemaal groen. De app staat in de map Apps.

**Vandaag gedaan**

- Alle schermen nagelopen op schermafbeeldingen: licht, donker en in het kleinste venster (1100 × 700). Hersteld:
  - Rapporten: bij "Budget tegen werkelijk" en "Diverse uitgaven" liep de rij tabbladen buiten het venster en
    schoof het hele scherm opzij. De knoppen van zo'n rapport staan nu onder de tabbladen. In een smal venster
    worden de tabbladen een keuzemenu.
  - Instellingen: in een smal venster brak de titel af ("Instellin-gen"). De tabbladen komen dan onder de titel.
  - De oude naam "Spaaroverboekingen" stond nog op tien plekken (knoppen, uitleg, twee foutmeldingen). Het is
    overal "Verrekenen met spaar".
  - Engels "Trackingcategorieën" vervangen door Nederlandse uitleg (Instellingen › Tags).
  - Te lichte grijze bijschriften leesbaarder gemaakt (Potten, Rapporten › Per omschrijving, Maandgrid, Tags).
- Voorbeelddata uitgebreid (versie 2):
  - per kind spaargeld, kleedgeld en zakgeld als potten;
  - het spaardoel "Studie en rijbewijs", opgebouwd uit onderdelen, met een tag per kind voor de rijlessen;
  - vaste stortingen, zodat spaardoelen en de vooruitblik echte maandbedragen tonen;
  - een vooruitblik voor de rentepot "Rente privélening".

  Een voorbeelddatabase van een oudere versie vult de app vanzelf opnieuw. Dat geldt alleen voor het
  voorbeeldbestand, nooit voor de eigen administratie.
- Telefoondashboard nagekeken met voorbeelddata, op 375 punten breed, licht en donker. Het hoofdgetal is nu
  "Nog te besteden deze maand", net als op het Dashboard van de Mac, met "Besteedbaar nu" eronder. Geen
  horizontaal schuiven. De tweede back-upmap is goed aangesloten: hij wordt gebruikt bij afsluiten (als
  "Back-up maken bij afsluiten" aan staat) en bij "Maak nu back-up".
- Hulpje voor het nalopen: `HomeFinance --snapshot <map>` schrijft ook `telefoon.html`. Met `--size 1100x700` teken
  je op een andere venstergrootte.

**21 november (nog niet gecommit)**

- **6a, downloadinstructie op Transacties.** Onder de rekeningen staat een rustig blok: download de CSV-export
  (zip, één bestand per rekening) van welke rekeningen, en van welke dag tot en met vandaag. De begindag is de
  vroegste laatste banktransactie over alle rekeningen; die dag zit er bewust nog in, overlap kan geen kwaad.
  Zonder eerdere import: vanaf de startdatum van het beginsaldo. Aanwijzen toont per rekening de laatste
  banktransactie. Berekening: `Insight.downloadAdvice` (5 tests).
- **6b, voorgestelde omschrijving slim kiezen.** Bij een overboeking met een korte eigen tekst ("Zakgeld") stelt
  de app die tekst voor; bij pin, incasso, iDEAL, gestructureerde, zakelijke of lange teksten de tegenpartij.
  Een omschrijving uit een regel gaat altijd voor. Regels matchen precies als eerst; een geleerde regel legt de
  eigen tekst niet vast, zodat elke overboeking haar eigen tekst houdt. `LabelCleaner.suggestedLabel` (26 testgevallen).
- **6c, potten op alfabet in alle pot-kiezers** (Nakijken, Transacties, verrekenen, Regels, Vaste stortingen,
  Instellingen › Jaar, Potten, Verrekenen met spaar): per groep op alfabet, Nederlandse sortering. Eén functie:
  `Insight.pickerOrder`.
- 477 tests in 84 suites, allemaal groen. Schermen nagekeken met `--snapshot` (voorbeelddata). De open
  keuzelijsten zelf zijn op schermafbeeldingen niet te zien; de volgorde is met een test gedekt.

**Openstaand:** zie "Nog te doen, in volgorde" en "Grotere schermpunten" hieronder.

## Stand per onderdeel

| Onderdeel | Stand |
|---|---|
| Importeren met naad op saldo (`HFImport`) en importvenster | Klaar, 71 tests. In gebruik: de eerste import van de gebruiker (14 november) sloot aan op het beginsaldo. |
| Nakijken, boeken, regels (`HFRules`, `HFBudget`) | Klaar en in gebruik. Tags direct zichtbaar en aan te maken bij nakijken (16 november). Regels alleen met toestemming ("Onthoud als regel", 6i, 21 november). |
| Vaste storting met verdeling en herkenning | Klaar, met scherm (Potten › Vaste stortingen). |
| Potten: beginbedrag, in de min, spaardoel (ook uit onderdelen), vooruitblik met projecten | Klaar, met schermen. |
| Verrekenen met spaar (twee richtingen, boekt bij afvinken, bankregel hangt er later aan) | Klaar, met scherm. Open verrekeningen tellen mee in "nog te besteden". Na een sluitende import stemt de app vanzelf af. |
| Verrekenen per tag (Tanken) | Klaar: schakelaar "Verrekenen" bij Instellingen › Tags, acties bij Transacties en Nakijken. |
| Totalen per omschrijving, aanvullen bij typen, bijna-dubbelen, samenvoegen | Klaar: Rapporten › Per omschrijving (met samenvoegen) en aanvullen in de omschrijvingsvelden van Transacties en Nakijken. |
| Begrotingsmaand ("telt mee in"), post afvinken, maandbalans met wat-als, export naar Excel, rekenen in bedragvelden | Klaar. |
| Dashboard met "Nog te besteden deze maand" als hoofdgetal | Klaar (16 november). Meldingen over verrekeningen zonder bankregel staan in één regel. |
| Telefoondashboard (`HFPublish`, tabblad Telefoon, tweede back-upmap) | Klaar, 17 tests. Nagekeken op 20 november met voorbeelddata (375 punten, licht en donker). Nog niet op een echte iPhone geopend. |
| Voorbeelddata (`HFBackup`) | Versie 2 (20 november): potten per kind, spaardoel uit onderdelen met tags per kind, vaste stortingen, vooruitblik rentepot. 42 tests in de module. |
| Regels leren uit Excel-historie en bankexport (`HistoryRuleSeeder`) | Module klaar, 63 tests in `HFRules`. De knop in het scherm Regels ontbreekt nog; die hangt aan de historie-import. |
| Excel-historie importeren (`HFHistory`) | In de wacht (besluit 14 november). Gebouwd, 50 tests op nagebootste bestanden. **De proefdraai op de echte Excels is mislukt; er is niets geïmporteerd.** De oplossing staat hieronder; de code is nog niet aangepast. |
| Tijdlijn van de bouw als HTML-pagina | Klaar: `docs/tijdlijn.html`. |
| Checklist voor de volgende import | Klaar: `docs/checklist-volgende-import.md`. |

## Nog te doen, in volgorde

1. **De volgende import** met de checklist (gebruiker). De afwijkingen terugmelden; daarna herstellen wat niet
   klopt.
2. **Beslissen** wat er vanaf december gebeurt met de kindgerelateerde posten (kindgebonden budget, zang- en
   dansles): aanpassen of laten vervallen (gebruiker, uit de checklist).
3. **Nagaan** of de 6 reserveringsregels die op 14 november nog niet aan een pot gekoppeld waren, inmiddels
   gekoppeld zijn (gebruiker; niet in de code te zien).
4. **Telefoondashboard aanzetten** bij Instellingen › Telefoon (map kiezen) en de pagina op de iPhone openen
   (gebruiker).
5. **Met de hand testen** wat op schermafbeeldingen niet te zien is: klikken, vensters en slepen. Bijvoorbeeld
   de popover en het dubbelklikken in het maandgrid, het detailpaneel van een pot met de vooruitblik, de vensters
   Vaste stortingen, Nieuwe pot en Splitsen.
6. **Grotere schermpunten** hieronder oppakken, als de gebruiker dat wil.
6a, 6b en 6c (wensen van 21 november) zijn gebouwd op 21 november; zie "21 november" hierboven. **Maar zie
   "Let op" bovenaan: die versie werkte niet bij de gebruiker en is teruggedraaid.**
6a. **Downloadinstructie op Transacties** — opnieuw gebouwd, klaar (21 november), nog niet geïnstalleerd.
   Onder de rekeningkaarten staat één rustig blok: "Bijwerken: download bij de bank de CSV-export (zip, één
   bestand per rekening) van … , van … tot en met …", met daaronder waar de begindag vandaan komt en dat overlap
   geen kwaad kan (dubbele regels worden overgeslagen). Begindag: de vroegste laatste banktransactie over alle
   niet-gearchiveerde rekeningen (die dag bewust als overlap); zonder eerdere import de startdatum van het
   beginsaldo. Aanwijzen toont per rekening de laatste banktransactie.
   Verschil met de versie uit `16b21a1`: rekenwerk én teksten zitten in `HFInsight/DownloadAdvice.swift`
   (6 tests in `DownloadAdviceTests`); de view is gewone tekst die over meer regels afbreekt, zonder
   `.fixedSize` (die kon in een laag venster de kop van het scherm boven uit beeld duwen; niet bewezen als
   oorzaak van de eerdere storing). De zelftest controleert nu op Transacties, op de huidige én de kleinste
   venstermaat (1100 × 700), dat de kop onder de werkbalk zichtbaar is, dat het downloadblok in beeld staat
   en dat het onder de kop staat (meetpunt `.selfTestProbe`, doet buiten de zelftest niets).
   Testronde met voorbeelddata: GESLAAGD (498 tests, zelftest 31 OK). Nog: testronde op een kopie, installeren,
   en de gebruiker laten kijken naar de kop van Transacties en de zijbalk.
6b. **Voorgestelde omschrijving slim kiezen** — opnieuw gebouwd, klaar (21 november), nog niet geïnstalleerd.
   Bij een overboeking met een korte, eigen tekst ("Zakgeld") stelt Nakijken (en Transacties) die tekst voor; bij
   pin, geldautomaat, incasso, iDEAL (transactiecodes als BEA, GEA, INC, IDB), gestructureerde tekst (`/…/`,
   "Naam:", kenmerken, factuurnummers, lange rijen cijfers), zakelijke woorden of een lange tekst de tegenpartij.
   Een omschrijving uit een regel gaat altijd voor. Regels matchen precies als eerst.
   Ingepast in 6i ("Onthoud als regel"):
   - Laat de gebruiker de eigen tekst staan, dan legt het regelconcept géén vaste omschrijving vast; elke
     volgende overboeking houdt haar eigen tekst. De samenvattingszin noemt dan geen omschrijving.
   - Kiest de gebruiker bewust iets anders (ook de naam van de tegenpartij bij een overboeking), dan komt dat
     in de regel en in de zin ("omschrijving 'J. Voorbeeld'").
   - Wijzigt de gebruiker bij een bestaande regel alleen de post, dan blijft de omschrijving van die regel staan
     (`applyChoice` met lege omschrijving = voorstel overgenomen). Vervangt hij de omschrijving van de regel
     door de eigen tekst, dan legt de bijgewerkte regel geen omschrijving meer vast.
   - Regeleditor: het lege veld Omschrijving toont "eigen tekst of tegenpartij", met uitleg in de hulptekst.
   - Het kopje rechts in Nakijken blijft de tegenpartij tonen (wat is het); het veld Omschrijving de eigen tekst.
   `LabelCleaner.suggestedLabel` (logica als in `16b21a1`), 31 testgevallen in `SuggestedLabelTests`. Het oude
   `learn` is niet aangepast (de app gebruikt het niet meer).
   Testronde met voorbeelddata: GESLAAGD (508 tests, zelftest 31 OK). Nog: testronde op een kopie, installeren,
   en de gebruiker laten kijken bij een overboeking met een eigen tekst en bij "Onthoud als regel".
6c. **Potten op alfabet in alle pot-kiezers** — opnieuw gebouwd, klaar (21 november), nog niet geïnstalleerd.
   In elke keuzelijst met potten staan binnen de groepen (Reserveringspotten, Spaarpotten) de potten op
   alfabet, hoofdletterongevoelig en op Nederlandse sortering; "Nee", "Geen pot" en "Kies een pot" blijven
   bovenaan. Eén functie: `Insight.pickerOrder` (`HFInsight/PickerOrder.swift`, 6 tests in `PickerOrderTests`).
   De schermen sorteren bij het laden van hun gegevens, niet in de views: Transacties (`TransactionsLookups`,
   dus ook filter, detail, nieuwe boeking, splitsen, verrekenen en het menu "Pot"), Nakijken (`ReviewStore`),
   Regels en de regeleditor (`RulesData`), Instellingen › Jaar (`SettingsYearData`), Vaste stortingen
   (`PotsDistData`), Verrekenen met spaar (`ReimbData.potChoices`) en bij Potten het menu bij boekingen zonder
   pot en "Verplaats naar andere pot" (`PotsData.pickerPots`). Het overzicht Potten en sparen (per persoon)
   en de lijst per pot bij Verrekenen met spaar zijn niet veranderd.
   Verschil met `16b21a1`: de databasequery's zijn ongewijzigd (ook op het startscherm Transacties); er wordt
   alleen achteraf in het geheugen gesorteerd. De zelftest controleert zelf (los van `pickerOrder`) dat de
   pot-kiezers van Transacties en Nakijken laden met per soort alfabetische potten en logt alleen het aantal en
   "volgorde OK/FOUT". Aangetoond: zonder de sortering op Transacties faalt de zelftest.
   Testronde met voorbeelddata: GESLAAGD (514 tests, zelftest 33 OK). Nog: testronde op een kopie, installeren,
   en de gebruiker een paar pot-kiezers laten openen (Transacties, Nakijken, Regels).
6e. **Vaste storting niet herkennen bij een heel ander bedrag** — klaar (21 november), nog niet geïnstalleerd.
   Wat er gebouwd is: `DistributionService.recognize` stelt aan de spaarkant geen verdeling meer voor als het
   bedrag minder dan de helft of meer dan anderhalf keer het totaal van de storting is (`isFarFromTotal`); het
   wordt een twijfelgeval "lijkt een losse overboeking" (`looksSeparate`). Bij een kleiner verschil blijft de
   verdeling met "verschil naar". In Nakijken kan de gebruiker bij een herkende storting aan de spaarkant altijd
   wisselen: "Niet de vaste storting: één pot kiezen" en "Toch de vaste storting …". Aan de betaalkant staat er
   één zin uitleg zodra bij een overboeking met de eigen spaarrekening verrekenen of een pot wordt gekozen
   (`SavingsTransferService.ownSavingsWarning`); boeken blijft mogelijk. Bij Transacties wordt een vermoedelijk
   losse overboeking niet als storting getoond. Tests in `LosseOverboekingTests`.
   Oorspronkelijke melding: Een losse overboeking van
   betaal naar spaar werd aan de spaarkant herkend als de maandelijkse vaste storting (zelfde tegenrekening),
   ook al scheelde het bedrag sterk; het verschil kwam in één pot en alle reserveringspotten kregen hun
   maandbedrag dubbel. `DistributionService.recognize` (doelkant): bij een groot verschil geen verdeling
   voorstellen maar twijfel. En: een pot aan de betaalkant van een overboeking naar spaar niet stilzwijgend
   als "verrekenen met spaar" behandelen (waarschuwen). Data van de gebruiker is met de hand hersteld.
   Ook: de gebruiker vindt het onderscheid niet vanzelfsprekend tussen "verrekenen" (bij de aanleiding: geld
   voor een pot staat op betaal) en de overboeking zelf (geen verrekenen). Waarschuw als bij een overboeking
   naar of van de eigen spaarrekening "Verrekenen met spaar" wordt gekozen, met één zin uitleg.
6f. **Regels met "verrekenen met spaar" kijken naar de richting** — klaar (21 november, nog niet geïnstalleerd).
   Aanleiding: een regel op de rekening van een kind met verrekenen gold ook voor zakgeld dat naar dat kind ging.
   Nu heeft elke regel `reimburseDirection` (geld erin / geld eruit / beide, nieuwe migratie v9). In de andere
   richting stelt de regel post, omschrijving en tags voor, zonder verrekenen en zonder pot, met zekerheid laag
   en een melding: een twijfelgeval in Nakijken. Leren legt de richting vast; zakgeld zonder verrekenen boeken
   laat het verrekenen van de regel voor geld erin staan. Bestaande regels met verrekenen: richting van hun
   laatste boeking met verrekenen, anders "geld erin". Regels waar verrekenen al met de hand uit staat (drie bij
   de gebruiker) veranderen niet. Bij Regels staat in de lijst "verrekenen met spaar bij geld erin", en in de
   editor onder "Verrekenen met spaar" een keuze "Verrekenen bij: geld erin / geld eruit / beide". Details in
   `docs/api/HFRules.md` en de spec (Verrekenen met spaar).
6g. **Startbedrag op een verrekentag, en meetellen in "nog te besteden"** — klaar (21 november), nog niet
   geïnstalleerd of gecommit.
   - Migratie `v10-tag-start-spendable`: op `tag` de kolommen `startAmount` (standaard 0), `startDay`,
     `startSettlementId` en `countsInSpendable` (standaard uit). Bestaande tags: geen startbedrag, telt niet mee.
   - `HFBudget`: `SettlementService.setStart(db, tagId:, amount:, day:)`; `open` geeft ook `start`;
     `settle(..., includeStart:)` neemt het startbedrag mee als openstaande post; `delete` zet het weer open.
     `TagService.setCountsInSpendable`; `update` laat de nieuwe velden staan.
   - `HFInsight`: `TagSettlementSummary` met `openStart` en `countsInSpendable` (startbedrag zit in `outstanding`,
     telt als 1 in `openCount`); `settlementStart`; `SettlementDetail.startAmount`. `Spendable.returningTags` /
     `returningTotal` tellen mee in "besteedbaar nu" en dus ook in "nog te besteden deze maand" (alleen lopend
     jaar). Kerncijfers versie 2: `besteedbaarNu.terugTeKrijgen` en `tag.<id>.openstaand|startbedrag|teltMee`.
   - Schermen: Instellingen › Tags onder "Verrekenen": regel "Startbedrag" (Voeg toe… / Wijzig…, dag voorgesteld
     op de beginstand) en schakelaar "Telt mee in nog te besteden". Verrekenen-sheet toont het startbedrag als
     aan te vinken post; de historie noemt het. Dashboard: regel "+ Komt nog terug: <tag>" met één zin uitleg.
   - De telefoonpagina rekent het mee via `spendable`, maar toont (nog) geen aparte regel; dat kan bij 6l.
     De trendgrafiek (`spendableSeries`) rekent het niet mee.
   - Tests: `SettlementStartTests` (HFBudget, 3), `SettlementStartInsightTests` (HFInsight, 4),
     `TagStartMigrationTests` (HFCore, 1). testronde.sh met voorbeelddata: GESLAAGD (534 tests, zelftest 33 OK).
     De voorbeelddata heeft geen verrekentag; de nieuwe schermdelen zijn niet door de zelftest gedekt en niet met
     de hand in de app geprobeerd.
   - Testronde met een kopie: verwacht als verschillen alleen de nieuwe sleutels (`(ontbreekt) → …`); zolang
     niemand een startbedrag of "telt mee" instelt, blijven `besteedbaarNu` en `nogTeBestedenDezeMaand` gelijk.
6h. **Tags alleen op de betaalrekening, en filteren op tag** — klaar (21 november), nog niet geïnstalleerd of
   gecommit. (Aanleiding: een tag met één boeking op spaar was in Transacties onvindbaar omdat daar de
   betaalrekening geselecteerd stond.)
   - `HFBudget` weigert een tag op een boeking van een spaarrekening met `BudgetError.tagOnSavings` (boeken,
     handmatige boeking, bewerken, `setTags`, verplaatsen naar spaar). Tags die er al stonden blijven staan,
     mogen bij bewerken en opnieuw boeken mee en mogen weg; er komt niets bij. Geen migratie, geen data
     aangeraakt. Nieuw: `EntryService.tagsAllowed(db, accountId:)`.
   - Regels stellen op een spaarrekening geen tag meer voor (`RuleMatcher`).
   - Schermen: bij een spaarrekening is de tagkeuze weg in Nakijken, Transacties (detail, menu's, toets T,
     rechtsklik) en Nieuwe boeking, met de zin "Tags kunnen alleen op boekingen van de betaalrekening." Staat
     er nog een tag van vroeger op een spaarboeking, dan staat die er met "Tag verwijderen" (detail) of
     "Tag ‘…’ verwijderen" (menu's). Splitsen had geen tagkeuze.
   - Instellingen › Tags: "n boekingen" is een link. Die opent Transacties op de betaalrekening (die met de
     meeste boekingen met die tag) met alleen het filter op die tag, alle maanden. Staan er ook boekingen op
     spaar, dan staat eronder "waarvan m op spaar". Logica: `Insight.tagUsage`, `Insight.tagFilterTarget`.
   - Tests: 6 in `TagOnSavingsTests` (HFBudget), 4 in `TagUsageTests` (HFInsight), 1 in `MatchingTests`;
     één bestaande verrekentest zet zijn spaar-tag nu rechtstreeks in de database. Testronde met
     voorbeelddata geslaagd (526 tests, zelftest 33 OK).
   - Nog te doen door de orchestrator: testronde op een kopie, installeren; de gebruiker de link bij
     Instellingen › Tags laten proberen en kijken hoeveel tags er nog op spaar staan.
6i. **Regels alleen met toestemming en aan te passen vanuit Nakijken** — klaar (21 november, nog niet
   geïnstalleerd). De app leert niet meer stil: boeken in Nakijken en in Transacties (boeken, toewijzen aan een
   post of pot) maakt of wijzigt geen regel meer.
   - Nakijken: onder "Waar hoort dit bij?" staat het vinkje "Onthoud als regel", **standaard uit**. Aan: één
     samenvattingszin uit `RuleEngine.summary` ("Voortaan bij Stichting X: post Divers, verrekenen met pot Y bij
     geld eruit, omschrijving 'Z'") en "Aanpassen…", dat de regeleditor als sheet opent, voorgevuld met
     voorwaarden en acties. De regel wordt bewaard bij het boeken, zoals hij er staat.
   - Deed een regel het voorstel en kiest de gebruiker iets anders: "Regel bijwerken met deze keuze" (standaard
     uit), met dezelfde zin en "Aanpassen…". Zonder vinkje blijft de regel ongewijzigd: een uitzondering.
     Neemt de gebruiker het voorstel ongewijzigd over, dan staat er geen vinkje en telt de regel als gebruikt.
   - Bij "Waarom dit voorstel?" (Meer opties): "Regel aanpassen…" opent die regel in de editor; bewaren geldt meteen.
   - Niet bij een splitsing, een vaste storting of een verrekening (daar leerde de app ook niet van).
   - Ongedaan maken na het boeken draait ook een bewaarde of bijgewerkte regel terug.
   - Logica in `HFRules/RuleProposal.swift` (`ruleProposal`, `applyChoice`, `afterBooking`, `summary`), 9 tests.
     Het oude `learn` roept de app niet meer aan.
   - Nog te doen door de orchestrator: de 15 bestaande, automatisch geleerde regels wissen (eerst een kopie);
     de gebruiker maakt ze bij volgende imports met aandacht opnieuw.
   - Mogelijke vervolgstap: ook in Transacties "Onthoud als regel" bij het boeken van een nieuwe transactie.
6j. **Namen van pinbetalingen opschonen** — klaar (21 november), nog niet geïnstalleerd of gecommit. De bank
   levert pinnamen als "Winkel Plaats >Plaats13.11.2026" of "857 A POINT SEAT S>AMSTERDAM11.11.2026".
   `LabelCleaner` haalt nu het deel vanaf ">" weg (plaats en datum, ook aan elkaar vast), een losse letter die
   van het afkappen overblijft ("S") en een los voorloopnummer van twee of meer cijfers: "Winkel Plaats",
   "A Point Seat". Staat er vóór ">" alleen een nummer, dan wordt de plaats de naam. Een ">" met een spatie
   erna en zonder datum ("Pijl > Boog") blijft staan; zonder ">" verandert er niets (ook "123 Inkt" niet).
   - Alleen nieuwe voorstellen veranderen (voorgestelde omschrijving, naam van een nieuwe regel). Bestaande
     boekingen en regels houden hun tekst.
   - Regels matchen niet op de opgeschoonde naam maar op de ruwe tegenpartij (genormaliseerd, "bevat"); dat is
     ongewijzigd. Een regel met "Winkel Plaats" als tegenpartij matcht dus nog steeds. Wel een bestaande
     beperking (niet door 6j): een **geleerde** regel voor zo'n pinnaam krijgt de hele ruwe naam mét datum als
     voorwaarde en past daardoor niet op een volgend bezoek. Zie de vervolgsuggestie hieronder.
   - Tests: `LabelCleanerTests` (met/zonder spatie, datum vast aan de plaats, voorloopnummer, zonder ">", alleen
     een nummer) en `MatchingTests.pinNameWithPlaceAndDateStillMatches`.
6k. **Geleerde regels voor pinnamen zonder plaats en datum** (voorstel, nog niet gepland). Bij leren uit een
   pinbetaling met ">" de voorwaarde "tegenpartij bevat" vullen met het deel vóór ">" in plaats van de hele
   ruwe naam, zodat de regel ook op een volgend bezoek past.
6k. **Schermfixes van 20 november opnieuw, in vier aparte stappen** (afspraak 21 november; na 6g). Elk met
   een eigen testronde en test door de gebruiker; bij problemen alleen die stap terugdraaien. Uit `70cab3b`
   als voorbeeld (`git show 70cab3b`), niet blind overnemen. Die commit lag onder de misgelopen release.
   1. Alleen teksten: overal "Verrekenen met spaar"; de Engelse tekst bij Tags in het Nederlands. — **klaar**
      (21 november, ronde 15). Knoppen "Naar Verrekenen met spaar", de uitleg en foutmeldingen (ook in HFBudget)
      zeggen nu "Verrekenen met spaar" of "verrekening met spaar"; Instellingen › Tags: "Kenmerken om uitgaven te
      volgen, zoals tanken of uit eten." Codecommentaar niet aangepast. Eén test volgt de nieuwe foutmelding.
   2. Leesbaarheid: te lichte grijze bijschriften iets donkerder. — **klaar** (21 november, ronde 16). Van
      `.tertiary` naar `.secondary` (past zich vanzelf aan in donker): Potten (bijschrift en "nog te verdelen" bij
      nul), Rapporten › Per omschrijving (aantallen "12×"), Maandgrid (kleine pictogrammen en bijschrift in de
      cel), Tags ("niet gebruikt", startbedrag "geen"). Geen layout-wijzigingen.
   3. Rapporten in een smal venster. Eerst de zelftest uitbreiden: elk scherm in gewone én kleinste
      venstermaat, zijbalk na elke stap zichtbaar. — **klaar** (21 november, ronde 17).
      - Zelftest: per scherm (Rapporten en Instellingen per tabblad, samen 20 haltes) op beide maten drie
        controles: kop zichtbaar, schuift niet buiten beeld, zijbalk zichtbaar. Plus: het venster blijft op de
        kleinste maat. Op de stand van ronde 16 gedraaid: alle andere schermen OK, maar Rapporten FOUT op alle
        tabbladen in de kleinste maat en op "Budget tegen werkelijk" en "Diverse uitgaven" ook in de gewone maat
        (het scherm werd tot 1390 punten breed en duwde de zijbalk links buiten beeld). De controle "titel op één
        regel" (Instellingen) zat er toen ook in en faalde op alle tabbladen van Instellingen in de kleinste maat;
        die komt pas mee in ronde 18.
      - Oorzaak: de zeven tabbladen zijn als segmentknop samen ongeveer 1135 punten breed (even brede vakjes).
      - Oplossing (geen `ViewThatFits`): de knoppen van het rapport (maandkeuze, "Toon alle posten") staan nu
        altijd onder de tabbladen. Het scherm meet de breedte die het krijgt; vanaf 1200 punten staan de
        tabbladen naast elkaar, daaronder zijn ze een keuzemenu. In het standaardvenster (1440 breed) blijven het
        dus tabbladen; in het kleinste venster en met een brede zijbalk een menu. Bekeken in snapshots op beide
        maten.
   4. Instellingen in een smal venster. — **klaar** (21 november, ronde 18). De tabbladen (ongeveer 685 punten)
      staan naast de titel vanaf 1150 punten schermbreedte, daaronder onder de titel; de titel breekt niet meer af
      ("Instellin-gen"). Zelfde aanpak als Rapporten: vaste keuze op de gemeten breedte, geen `ViewThatFits`.
      De zelftest controleert nu ook dat de titel van elk scherm op één regel staat (meetpunt `scherm-titel`);
      op de stand van ronde 17 faalde dat op alle zes tabbladen van Instellingen in de kleinste maat. Bekeken in
      snapshots op beide maten (tab Tags, langste ondertitel).
   Volgorde van de rondes: 6c (test), 6j, 6h, 6g, 6k-1 t/m 6k-4. Daarna nog te vragen: telefoondashboard
   met "Nog te besteden deze maand", voorbeelddata versie 2.
6l. **Telefoondashboard voor het gezin** — klaar (21 november), nog niet geïnstalleerd of gecommit. Op de
   telefoonpagina (`HFPublish`), in deze volgorde:
   1. hoofdgetal "Nog te besteden deze maand" (zoals het Dashboard op de Mac) met "Besteedbaar nu" eronder. Een
      verrekentag met "telt mee in nog te besteden" (6g) staat eronder als "Komt nog terug: <tag>";
   2. per gekozen eigenaar (kind) een kaart met het totaal en de potjes met saldo. Alleen de eigenaren die de
      gebruiker aanvinkt; een groep als "Kids" komt er dus niet op, tenzij die wordt aangevinkt;
   3. één gekozen spaarpot met het saldo nu en de verwachte stand over 3, 6 en 12 maanden, met
      `Insight.potForecast` (dezelfde vooruitblik als bij de pot). Geen naam in de code.
   - Instellen bij Instellingen › Telefoon, kaart "Voor het gezin": schakelaar plus vinkjes per eigenaar, en
     schakelaar plus keuzelijst met potten. Zolang er niets gekozen is, staan de onderdelen er niet op.
     Opgeslagen in `publish.options` (nieuwe sleutels; oudere instellingen worden gewoon gelezen). Geen migratie.
   - `PhoneDashboard.make` krijgt de opties mee; nieuwe velden `budget.returning`, `childPots`, `sharedPot`.
   - `--snapshot` schrijft nu ook `telefoon.html` met voorbeelddata (`--only telefoon`).
   - Bekeken op 375 px breed, licht en donker: geen horizontaal schuiven. De voorbeelddata heeft geen vaste
     stortingen, dus daar is de vooruitblik vlak (bij 6m een pot met stortingen meenemen).
   - Tests: 15 in `PhoneFamilyTests` (HFPublish), 2 bestaande aangepast aan het nieuwe hoofdgetal. Testronde met
     voorbeelddata GESLAAGD (549 tests, zelftest 33 OK). De kaart "Voor het gezin" in Instellingen is niet door de
     zelftest gedekt en niet met de hand geprobeerd.
   - Testronde met een kopie: geen nieuwe kerncijfers; verwacht geen verschillen.
   Na de installatie zet de orchestrator het telefoondashboard samen met de gebruiker aan en laat het op een
   echte iPhone bekijken.
6m. **Voorbeelddata versie 3, om te demonstreren** — klaar (21 november), nog niet geïnstalleerd of gecommit.
   Een verzonnen gezin waarmee alles van 6a–6l te laten zien is; de demo-route staat in de README
   ("Demonstreren"), de inhoud in `docs/api/HFBackup.md`.
   - `DemoData.version` = 3. `DemoData.openDemo` (uit `70cab3b`) vult een voorbeeldbestand van een andere of
     onbekende versie opnieuw; weigert de eigen administratie vóór er iets geopend wordt (ook via koppeling).
   - Voorbeeldmodus: de laatste 10 dagen van **beide** rekeningen ontbreken; Nakijken heeft de knop
     "Voorbeeldbestand importeren" (was: "Gebruik het voorbeeldbestand", alleen betaal-CSV). Die schrijft een zip
     zoals de bank hem levert (`DemoData.writeSampleArchive`) en opent hem met het gewone zip-importeren. Daarin:
     zakgeld (verrekenen bij geld eruit, 6f), geld terug van een kind (twijfel, 6f), "Oppas zaterdag" (eigen
     tekst, 6b), een rommelige pinnaam (6j), een losse overboeking naar spaar (6e) en de overboeking van een
     vastgelegde, nog niet afgevinkte verrekening met spaar ("Afvinken en aanhangen").
   - Uit versie 2 overgenomen: potten per kind (spaargeld, kleedgeld, zakgeld), "Studie en rijbewijs" met
     onderdelen (nu met eigenaar **Kids**), rijlessen met tag per kind, kleding uit kleedgeld, vooruitblik voor de
     rentepot. Nieuw: "Buffer gezin" met vooruitblik (verwachte wasmachine), Tanken verrekent met startbedrag en
     "telt mee in nog te besteden" en maandelijkse terugstorting (6g), regels zoals "Onthoud als regel" ze maakt
     (6i, 6f), pinnamen zoals de bank ze levert (6j), tags alleen op betaal (6h).
   - Vaste stortingen: bewust **één** ("Maandelijkse reserveringen", 28 potten). Versie 2 had er vier vanaf de
     betaalrekening; dan vraagt Nakijken bij een losse overboeking naar spaar eerst "Kies welke vaste storting"
     in plaats van "lijkt een losse overboeking" (6e kijkt pas naar het bedrag als er één kandidaat is). Zie 6n.
   - Telefoon (6l): na het vullen zet de app bij "Voor het gezin" Kind 1, Kind 2 en Buffer gezin aan
     (`DemoSupport.configurePhone`, ook bij `--voorbeeld` en `--snapshot`). Het dashboard zelf blijft uit.
   - Tests: `DemoDataTests` bijgewerkt, nieuw `DemoDataPotsTests`, `DemoDataVersion3Tests`,
     `DemoDatabaseFileTests` (HFBackup), `DemoArchiveTests` en `DemoPhoneTests` (IntegrationTests; die hangt nu
     ook af van HFPublish): de zip importeert foutloos, sluit aan op beide saldi en na boeken sluit elke import.
     Testronde met voorbeelddata GESLAAGD (563 tests, zelftest 33 OK, 152 kerncijfers).
   - Niet met de hand geprobeerd: de knop in de echte app en het vernieuwen van een bestaand voorbeeldbestand
     (de zelftest gebruikt `--voorbeeld`, niet de voorbeeldmodus). Geen migratie, geen invloed op de eigen
     administratie; op een kopie verwacht ik geen verschillen (niet gedraaid).
6n. **Losse overboeking bij meer vaste stortingen** (voorstel, nog niet gepland). `DistributionService.recognize`
   (spaarkant): passen er meer vaste stortingen op tegenrekening en geen enkele op bedrag, dan nu "kies welke";
   beter: als het bedrag ver van álle totalen ligt, meteen "lijkt een losse overboeking".
6n. **Keuzelijsten met posten op alfabet** — klaar (21 november, ronde 14), nog niet geïnstalleerd. In alle
   post-kiezers (Nakijken "Waar hoort dit bij?", vaste storting "Hoort bij post", regeleditor, splitsen, nieuwe
   boeking, transactiedetail, het menu "Post" in de lijst en het filter) staan de posten binnen UIT en IN op
   alfabet, hoofdletter- en accentongevoelig, Nederlandse sortering ("Pot 2" vóór "Pot 10"). "Divers (geen vaste
   post)" en "Geen" blijven bovenaan. De regeleditor heeft geen kopjes: eerst de UIT-posten op alfabet, dan de IN.
   - Eén plek: `Insight.itemPickerOrder` in `HFInsight/PickerOrder.swift`, naast `pickerOrder` en met dezelfde
     `compareNames`. Toegepast waar de schermen hun posten laden (`TransactionsLookups`, `ReviewStore`,
     `PotsDistData`, `RulesData`). Het maandgrid en het jaarplan (Instellingen › Jaar) houden hun eigen volgorde.
   - Tests: 5 in `ItemPickerOrderTests`. De zelftest controleert de volgorde van de post-kiezers niet.
6o. **Eigen peildatum voor de gezamenlijke spaarpot op het telefoondashboard** — klaar (21 november, ronde
   19), nog niet geïnstalleerd. Op de telefoonpagina staat bij de gezamenlijke spaarpot onder 3, 6 en 12
   maanden een datumveld "Stand op een eigen datum" en daaronder een inklapbare lijst "Stand per maand".
   - De Mac zet de verwachte stand in de pagina tot 36 maanden vooruit (in te stellen bij Instellingen ›
     Telefoon, 12 … 120): per maand voor de lijst en per dag waarop de stand verandert voor het datumveld. Zelfde
     berekening als de vooruitblik bij de pot (`Insight.potForecast`), dus dezelfde uitkomst als "Stand op …".
   - Een klein ingebouwd script toont de stand op de gekozen dag; geen internet of externe bestanden. Vóór
     vandaag of na het einde: een korte melding.
   - Zonder scripts (voorvertoning van Bestanden, PDF) is het datumveld verborgen en staat alleen de stand per
     maand er. Op een echte iPhone niet gecontroleerd.
   - Tests: 7 in `PhoneFamilyTests` (maandgegevens, stappen gelijk aan de vooruitblik, horizon instellen en
     begrenzen, opslaan, pagina, veilige scripttekst). Bekeken op 375 px, licht en donker, met geldige, te vroege
     en te late datums.
6d. **Versie zichtbaar in Instellingen › Over** — klaar (21 november). `scripts/run.sh` zet bij elke build de
   korte commit-hash (met een `+` als er niet-gecommitte wijzigingen waren) en de bouwdatum in `Info.plist`
   (`HFBuildCommit`, `HFBuildDate`; `CFBundleVersion` is het aantal commits). Over toont bv. "Versie 1.0 ·
   gebouwd 21-11-2026 14:50 · 7931616"; zonder die gegevens (`swift run`, `swift build`) "ontwikkelversie". De
   tekst komt uit `BuildInfo` in HFCore (met tests). De zelftest zet dezelfde tekst als tweede regel in zijn log.
7. **Excel-historie** (in de wacht): `HFHistory` aanpassen volgens de oplossing hieronder, proefdraaien, pas
   importeren als de jaren kloppen. Daarna de knop "Leer regels uit bankhistorie" in het scherm Regels.
8. **Code-review** door een developer voordat de app de enige administratie wordt (zie de spec).

## Grotere schermpunten (nalopen van 20 november)

Niet hersteld omdat het een keuze in de vormgeving is of meer werk dan een kleine reparatie:

- **Maandgrid:** de bedragen van toekomstige maanden en de nog open bedragen staan in licht, cursief grijs. Dat
  is bewust, maar ze zijn slecht leesbaar, in donker nog iets meer dan in licht. Overwegen ze iets donkerder te
  maken.
- **Rapporten, grafieken:** het bedrag boven een staaf valt soms op de stippellijn van het gemiddelde (bv.
  "€ 134" en "€ 115" bij Tanken).
- **Rapporten › Per omschrijving:** lange namen worden in de lijst afgekapt ("Restaurant De Verzonnen…"). De
  volledige naam staat rechts boven het detail en verschijnt bij aanwijzen.
- **Smal venster (1100 punten):** in Importeren en nakijken worden namen in de lijst afgekapt ("Tuincentru…"); het
  detail rechts toont de volledige naam.
- **Twee namen voor hetzelfde:** het rapport heet "Categorieën", de instelling "Tags". Kies één woord.
- **Telefoon:** de spaarpotten staan niet per persoon gegroepeerd zoals op de Mac, en met veel potten wordt de
  pagina lang. Het onderdeel "Potten" kan bij Instellingen › Telefoon uit.
- **Voorbeeldmodus:** uitgeschakelde knoppen (Telefoon, Back-up) zijn nauwelijks leesbaar. Dat is de stijl van
  macOS; met de eigen administratie zijn ze gewoon aan.
- **Schakelaars** (Regels, "Wat als…") tonen op de schermafbeeldingen geen accentkleur, aan of uit zie je alleen
  aan het knopje. Waarschijnlijk komt dat doordat het venster bij de opname niet actief was. Live controleren.

## Proefdraai Excel-historie: wat er misging en hoe het moet

De lezer stemt voor 17 van de 18 jaren niet overeen met de totalen in de bladen. Oorzaken, vastgesteld op de
echte bestanden (alleen structuur en sommen bekeken):

1. **Rijen zonder omschrijving zijn echte boekingen.** De lezer slaat een rij zonder tekst in kolom A over als
   "totaalrij". In 2026 zijn dat twee gewone regels; samen precies het verschil in het eindsaldo.
   Een totaalrij herken je aan formules in de maandcellen, niet aan een leeg label.
2. **De bladen tellen per blok, niet op teken.** `IN` en `UIT` in het saldoblok zijn `SUM`-formules over vaste
   bereiken. Een positief bedrag in het UIT-blok telt bij UIT, een negatief bedrag in het IN-blok bij IN.
3. **In oudere jaren tellen ook RES-regels en hulprijen mee.** Tot en met ongeveer 2023 staan er maandbedragen
   in RES-regels en in rijen zonder IN/UIT/RES-voorvoegsel, en die zitten in het UIT-bereik van het blad.
4. **2010 heeft geen formules** in het saldoblok, alleen waarden.

**De oplossing:** laat de formules van het blad bepalen wat meetelt. Lees de `SUM`-bereiken uit de cellen `IN`
en `UIT` van het saldoblok. Elke cel met een getal (geen formule) binnen die bereiken is een boeking: binnen het
IN-bereik hoort hij bij inkomsten, binnen het UIT-bereik bij uitgaven. Of het een vaste post of een losse regel
is volgt uit de plek (boven `Totaal` of in een Various-sectie). Voor alle jaren met formules (2009, 2011–2026)
is gecontroleerd dat de som van die bereiken exact gelijk is aan de waarde in het blad. Cellen buiten de
bereiken (totaalrijen, herhaalde maandkoppen) tellen niet mee. Voor 2010 blijft de huidige werkwijze de
terugvaloptie.

Daarna: proefdraai opnieuw. Pas importeren als de jaren kloppen. Proefdraai-hulpje: een los pakketje dat
`HomeFinanceKit` gebruikt en `HistoryWorkbook.readBudget(url).summary(today:)` afdrukt (buiten de repo).

## Bekende beperkingen

- De schermen zijn op schermafbeeldingen nagelopen (licht, donker, kleinste venster). Klikken, vensters en
  slepen zijn nog niet met de hand getest.
- Datum en maandkolom: de app leidt de maand af uit de datum. Een paar Excel-regels staan bewust in een
  naastgelegen maandkolom en vallen in de app dus in een andere maand. Met "telt mee in" kan een boeking in een
  andere maand meetellen.

## Eerder

### 16 november 2026

- Dashboard: "Nog te besteden deze maand" (besteedbaar eind van de maand) is het hoofdgetal; "Besteedbaar nu" staat eronder.
- Administratie van de gebruiker hersteld (met kopie `homefinance-voor-herstel-november.sqlite`): 11 posten voor
  november afgevinkt die vóór de start op 8 november betaald waren, 3 posten afgevinkt als "vervalt in november"
  (kindgebonden budget, schoonmaak, zang- en dansles), kinderbijslag als een derde van het kwartaalbedrag per maand op zijn
  verzoek: telt zo in het maandoverzicht en in de forecast.
- Vergelijking met de Excel van de gebruiker: saldi en alle 35 potten gelijk aan zijn Excel (2). "Nog te besteden" in
  november wijkt af van zijn Excel-forecast, volledig verklaard: kinderbijslag per maand, een rente-reservering
  die in de Excel apart op de betaalrekening staat (in de app hoort die in een pot op spaar; nog niet overgemaakt),
  en het verschil tussen werkelijke en geplande bedragen.
- De open punten van die dag zijn klaar (commit `9cba8b0`): open verrekeningen met spaar tellen mee in "nog te
  besteden", de voorbeelddata heeft bankregels bij de verrekeningen en de meldingen staan in één regel.

### 14 november 2026, einde van de dag

- De gebruiker is gestart: 2 rekeningen, 31 posten, 35 potten met beginbedrag en een vaste storting staan in zijn
  administratie; de eerste bankimport sloot aan op het beginsaldo (betaal: 13 nieuw; spaar: 4 nieuw).
- Gebouwd en getest (435 tests): vaste storting met herkenning, pot met beginbedrag, spaardoel (ook uit
  onderdelen), vooruitblik met projecten, potten in de min, afvinken, begrotingsmaand, verrekenen per tag,
  verrekenen met spaar (twee richtingen, boekt bij afvinken), totalen per omschrijving met aanvullen en
  samenvoegen, maandbalans met wat-als, export naar Excel, rekenen in bedragvelden, telefoondashboard.
- Wat die dag nog openstond: de tijdlijn (klaar), voorbeelddata met de nieuwe onderdelen (klaar op 20
  november) en de schermen nalopen (op schermafbeeldingen klaar op 20 november; met de hand nog niet). De
  reserveringsregels zonder pot, de historie-import en de knop "Leer regels uit bankhistorie" staan hierboven
  bij "Nog te doen".

### Koerswijziging 14 november 2026

- **Start met alleen beginstanden**, geen historie. De gebruiker richt zelf in (posten, potten met beginbedrag)
  om de app te leren kennen. De historie-import staat in de wacht; de oorzaak van de mislukte proefdraai en de
  oplossing staan hierboven en blijven geldig voor later.
- **Vaste storting met verdeling** wordt een eigen instelling (naam, potten met bedrag, totaal); er kunnen er
  meer zijn. Vervangt het maandbedrag per pot en de RES-regels als bron van de verdeling.
- **Een post voor een maand met de hand afvinken** als voldaan.
- **Een boeking kan in een andere maand meetellen** dan zijn datum (`Entry.period`); het saldo volgt de datum.
- Uitgevoerd: schema v4 tot en met v8, de logica in `HFBudget` en `HFInsight` en de schermen.

### Besluiten van 13 november 2026

- Overgang van Excel naar de app per **8 november 2026** (laatste boeking in de Excel). Daarna schaduwdraaien.
- De Excel bevat alleen echte bedragen; vooruit ingevulde verwachtingen haalt de gebruiker altijd weer weg.
- De naad tussen Excel-historie en bank wordt op **saldo** gezocht, niet op datum.
- "Gereserveerd" op de betaalrekening is vervallen; dat geld gaat naar een pot op de spaarrekening.
- "Tijdelijk anti-rood" volgt uit boekingen met de markering *tijdelijk geleend van spaar*.
- Back-up naar iCloud Drive; dashboard voor de telefoon als bestand in een cloudmap (geen hosting).

## Later (afspraak 23 november 2026)

Drie kleine afwijkingen tussen app en spec, gevonden bij het bijwerken van de spec:
1. **Rapporten** blijft voorlopig weg uit de zijbalk (besluit gebruiker 29 november): de huidige rapporten waren niet
   logisch en het is nog niet duidelijk welke rapporten wel nuttig zijn. Backlog: later samen bepalen welke
   rapporten er komen; tot dan het scherm laten staan in de code, niet in de zijbalk.
2. ~~**"Vrij te besteden"** staat nog op de telefoonpagina (onder het hoofdgetal en als titel van de trendgrafiek) en in
   Rapporten; weghalen of hernoemen, net als op het Dashboard.~~ **Klaar (29 november 2026):** op de telefoonpagina
   staat onder het hoofdgetal nu dezelfde korte rekensom als op het Dashboard ("Nog verwacht deze maand" klapt uit,
   zonder script); de trend heet "Nog te besteden per maand", ook bij Instellingen › Telefoon. De regel "Nog over
   te boeken van spaar" staat nu als "Nog over te boeken met spaar" onder Nog verwacht. Rapporten (niet in de
   zijbalk) is ongemoeid gelaten.
3. ~~**Trendgrafiek** rekent zonder "Komt nog terug"; gelijk trekken met het hoofdgetal.~~ **Klaar (29 november
   2026):** `Insight.spendableSeries` neemt voor het laatste punt (de peildag) `spendable(...).spendableEndOfMonth`,
   dus precies het hoofdgetal, op het Dashboard (Verloop van het jaar, nu "Verloop nog te besteden") en op de
   telefoon. De maandeinden daarvoor blijven saldo − minimaal − tijdelijk geleend: "Komt nog terug" en open
   verrekeningen zijn voor een voorbije maand niet terug te rekenen. Rapporten gebruikt dezelfde reeks en eindigt nu
   ook op het hoofdgetal. Tests: `trendEindigtOpHetHoofdgetal` (met een verrekentag die meetelt), `spendableSeries`
   en de telefoontests.

## Wens: kwartaal- en jaarinkomsten tellen in de maand van ontvangst (29 november 2026, keuze A; gebouwd)

Nu telt een kwartaalinkomst (bijv. kinderbijslag) elke maand voor een derde mee, ook vóórdat hij binnen is. De
gebruiker koos **A: tellen als het binnenkomt** ("het is de stand van dat moment; dan vertelt het echt wat je uit te
geven hebt; dat het later nog binnenkomt, bedenk ik zelf"):
- Een kwartaal- of jaarinkomst telt in "nog te besteden" en "nog verwacht deze maand" **alleen in de maand waarin hij
  verwacht wordt** (de gekozen maanden van de post), met het volle bedrag per keer; in de andere maanden niet.
- Geen verdeling over maanden, geen doorschuiven, geen startbedrag nodig.
- Eerst nagaan waar de huidige verdeling (in maand k van g telt k/g) zit en die voor inkomsten terugdraaien naar
  "volle bedrag in de verwachte maand". Uitgaven per kwartaal/jaar ongewijzigd laten, tenzij die dezelfde verdeling
  gebruiken: dan melden.
- Tests; kerncijfers veranderen (bedoeld), nieuwe basis na controle met de gebruiker.

**Gebouwd (29 november 2026, nog niet getest door de gebruiker).** De verdeling uit `f8738a5` (`incomeShares`,
`ExpectedShare`, de tekst "(1 van 3 delen, komt in jan)") is uit HFInsight gehaald. Een kwartaal- of jaarpost staat
nu alleen in "nog verwacht deze maand" in een maand waarin hij verwacht wordt, met het volle bedrag. Uitgaven per
kwartaal of jaar werden nooit verdeeld en zijn ongewijzigd. Vaste posten (status per maand) deed al niets met
delen; daar verandert niets. Tests: `QuarterlyIncomeTests` (kwartaalinkomst in een maand met en zonder
verwachting, jaarinkomst, effect op nog te besteden, rekensom telt op, uitgaven ongewijzigd). Spec, bouwpakket en
`docs/api/HFInsight.md` bijgewerkt. De maandbalans bij wat-als rekent kwartaal- en jaarposten nog steeds naar rato
per maand; dat is een planningsgetal, geen "nog te besteden", en is niet aangepast.

**Testronde op de voorbeelddata (peildag 29-11-2026):** alleen `nogTeBestedenDezeMaand` verandert, 14843.26 →
14656.60 (− € 186,66: het derde deel van de kinderbijslag van € 560 telt in november niet meer; die komt in januari).
Alle andere kerncijfers gelijk. **Op een kopie van de echte gegevens** zal `nogTeBestedenDezeMaand` om dezelfde reden
lager uitkomen (in november en december: een of twee derde van de kinderbijslag minder); beoordeel het verschil en
maak daarna een nieuwe basis.

## Besluit 29 november 2026: een boeking telt in de maand waarin ze valt

"Nog te besteden" moet vertellen wat er in die maand écht te besteden is. Daarom: **een boeking telt voor de
begroting in de maand van haar datum.** "Hoort bij maand" is alleen voor uitzonderingen. Ook als de Excel van de
gebruiker een betaling eind van de maand in de kolom van de volgende maand zette (bijv. de hypotheek rond de 28e),
volgt de app de datum. Geen instelling "hoort bij de volgende maand". Sluit aan bij keuze A voor kwartaalinkomsten
(tellen in de maand van ontvangst). Opgenomen in de spec (29 november 2026). In de code was dit al zo: een boeking
zonder "Hoort bij maand" telt in de maand van haar datum.

## Onderzocht en afgewezen: automatische bankimport (29 december 2026)

Een directe koppeling met ASN kan niet voor particulieren: de PSD2-API's van ASN zijn alleen voor partijen met een
vergunning. Via een vergunde tussenpartij (Enable Banking, gratis voor persoonlijk gebruik met eigen rekeningen)
kan het wel. Bij de proef bleek dat via PSD2 alleen **betaalrekeningen** beschikbaar zijn: de spaarrekening niet.
Die blijft dus een CSV nodig hebben, en dan levert de koppeling niets op (de download bij de bank blijft).
Besluit gebruiker: niet bouwen; de CSV-import blijft zoals hij is. Andere bevindingen: redirect-URL's moeten https
zijn, een koppeling is meestal 180 dagen geldig.
