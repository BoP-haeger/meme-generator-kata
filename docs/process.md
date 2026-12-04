# Prozess: Tickets umsetzen

So setzen Mensch und Agent ein Ticket (Issue F1–F10) um. Der Prozess gilt für jedes Ticket.

Tickets gelten als refined: Der Agent stellt keine fachlichen Rückfragen. Seine Annahmen schreibt er in die plan.md.

Die Implementierung entsteht in **Runden**. In jeder Runde bauen mehrere Agenten parallel Varianten. Der Mensch probiert sie aus und entscheidet dann: Entweder er übernimmt eine Variante, oder er startet eine neue Runde. Für die neue Runde legt er fest, welche Varianten neu entstehen oder weiterentwickelt werden und nach welchen Kriterien. Die Runden enden, wenn eine gute Implementierung gefunden ist.

Der Mensch greift an vier Gates ein:

| Gate | Was der Mensch tut |
| ---- | ------------------ |
| Gate 1 | bestätigt den Plan |
| Gate 2 | bestätigt die Tests |
| Gate 3 | entscheidet nach jeder Runde |
| Gate 4 | prüft den Pull Request und gibt ihn frei |

Die Arbeit teilen sich der Orchestrator und drei Subagents, siehe [Rollen](#rollen). Im Diagramm steht die Rolle in Klammern.

```mermaid
flowchart TD
  A["Issue lesen<br/>(Orchestrator)"] --> B["plan.md erstellen oder anpassen<br/>docs/plans/F&lt;n&gt;-&lt;slug&gt;.md<br/>(Orchestrator)"]
  B --> G1{{"🛑 Gate 1: Mensch bestätigt plan.md"}}
  G1 -- Änderungen --> B
  G1 -- ok --> C["Tests schreiben oder ergänzen,<br/>rot aus dem richtigen Grund, erfüllbar<br/>(test-writer)"]
  C --> G2{{"🛑 Gate 2: Mensch bestätigt Tests"}}
  G2 -- Änderungen --> C
  G2 -- "ok: Commit = Basis der Runde" --> R["Runde k festlegen (plan.md):<br/>welche Varianten, welche Vorgaben<br/>(Orchestrator)"]
  R --> W["Worktrees und Branches anlegen<br/>(git-agent)"]
  W --> P(("parallel"))
  P --> VA["Variante A<br/>(implementer)"]
  P --> VB["Variante B<br/>(implementer)"]
  P --> VN["Variante …<br/>(implementer)"]
  VA --> V["Ergebnisse nachprüfen, Vergleich:<br/>Tests, Lint, Typen, Diff, Lesbarkeit<br/>(Orchestrator)"]
  VB --> V
  VN --> V
  V --> UI["UI-Test: jede Variante auf eigenem Port<br/>Mensch probiert im Browser aus"]
  UI --> G3{{"🛑 Gate 3: Mensch entscheidet"}}
  G3 -- "gute Implementierung gefunden" --> M["Variante in Ticket-Branch mergen,<br/>Worktrees aufräumen<br/>(git-agent)"]
  M --> F["README, E2E und Video,<br/>Definition of Done<br/>(Orchestrator)"]
  F --> PR["Push, Pull Request nach main<br/>(git-agent)"]
  PR --> G4{{"🛑 Gate 4: Mensch prüft Pull Request"}}
  G4 -- "freigegeben" --> H["Merge nach main<br/>(Mensch oder git-agent)"]
  G3 -- "neue Runde" --> K{"Art der Befunde"}
  G4 -- "Änderungen nötig" --> K
  K -- "Anforderung falsch verstanden" --> B
  K -- "Fehler, den kein Test abdeckt" --> C
  K -- "nur neue Kriterien oder Wünsche" --> R
  V -- "alle Varianten abgebrochen" --> K
```

## Rollen

| Rolle | Art | Aufgaben | Darf nicht |
| ----- | --- | -------- | ---------- |
| **Orchestrator** | Hauptsitzung | Spricht mit dem Menschen und führt die Gates. Schreibt und pflegt die plan.md, legt Runden fest und beauftragt die Subagents. Prüft ihre Ergebnisse nach, erstellt Vergleich und UI-Test, schreibt README und Abschluss. Committet plan.md, bestätigte Tests und Docs auf dem Ticket-Branch. | selbst implementieren oder Tests schreiben |
| **test-writer** | Subagent, [`.claude/agents/test-writer.md`](../.claude/agents/test-writer.md) | Schreibt die Tests aus der Testliste gegen die Schnittstelle und weist nach, dass sie rot sind, aus dem richtigen Grund. Prüft außerhalb des Repos mit einer Wegwerf-Referenz, dass sie erfüllbar sind. | `src/`, plan.md oder Docs ändern; committen |
| **implementer** | Subagent, [`.claude/agents/implementer.md`](../.claude/agents/implementer.md), je Variante einer | Setzt eine Variante in seinem Worktree nach ihrer Vorgabe um, bis alles grün ist, und committet je Schritt auf seinem Branch. | Tests, plan.md oder Docs ändern; Branch wechseln; mergen, pushen, Pull Requests erstellen |
| **git-agent** | Subagent, [`.claude/agents/git-agent.md`](../.claude/agents/git-agent.md) | Legt Worktrees und Branches an und räumt sie auf. Mergt die gewählte Variante, pusht in den Fork, erstellt den Pull Request nach `main`. Mergt den Pull Request nach Freigabe. | Code, Tests oder Docs ändern; inhaltliche Konflikte lösen; Force-Push; ohne Gate handeln |

Subagents stellen dem Menschen keine Fragen. Sie melden an den Orchestrator, und der bringt offene Punkte an das passende Gate. Vom Menschen bestätigt gilt nur, was der Mensch selbst gesagt hat, niemals der Bericht eines Subagents.

## Phasen

1. **Issue lesen:** `gh issue view <n> -R BoP-haeger/meme-generator-kata` oder GitHub-MCP. Branch `feature/F<n>-<slug>` von `main` anlegen.
2. **plan.md erstellen** unter `docs/plans/F<n>-<slug>.md` mit diesen Abschnitten:
   - Link zum Issue. Die Akzeptanzkriterien werden nicht kopiert.
   - **Annahmen und Entscheidungen**, jeweils mit kurzer Begründung. Mehrdeutige Stellen entscheidet der Agent selbst.
   - **Schnittstelle**: Funktionen, Typen und Fehlercodes, gegen die die Tests laufen. Alle Varianten müssen sie einhalten.
   - **Testliste**: Verhalten → Testebene (Unit, API, E2E). Jedes Akzeptanzkriterium und jeder Prüffall ist mindestens einem Test zugeordnet.
   - **Runden**: je Runde die Varianten mit ihren Vorgaben, das Ergebnis und die Entscheidung an Gate 3.
   - **Status** für den Wiedereinstieg und **Abweichungen vom Prozess**.

   Für die plan.md gelten diese Regeln (siehe auch [Die plan.md pflegen](#die-planmd-pflegen)):
   - Sie enthält nur den gültigen Stand.
   - Jede Änderung am Vertragsteil ist ein eigener Commit nach dem Gate.
   - Das Protokoll bleibt knapp.
3. **🛑 Gate 1:** Der Mensch bestätigt die plan.md oder fordert Änderungen an. Danach: Commit.
4. **Tests schreiben (test-writer):**
   - Alle Tests aus der Testliste, nur gegen die Schnittstelle.
   - Neue Tests laufen rot, und zwar aus dem richtigen Grund, nämlich weil Verhalten fehlt. Ein Tippfehler im Test zählt nicht.
   - Mit einer Wegwerf-Referenzimplementierung außerhalb des Repos ist nachgewiesen, dass die Tests erfüllbar sind.
   - Der Orchestrator prüft das nach und legt dem Menschen eine Übersicht vor: Test → Akzeptanzkriterium.
5. **🛑 Gate 2:** Der Mensch bestätigt die Tests. Danach committet der Orchestrator. Dieser Commit ist die **Basis der Runde**.
6. **Runde festlegen:**
   - In der ersten Runde schlägt der Agent die Varianten vor. Die Vorgaben unterscheiden sich bewusst, sonst lohnt der Vergleich nicht.
   - Ab der zweiten Runde gilt, was der Mensch an Gate 3 entschieden hat:
     - **alle Varianten neu**, zum Beispiel nach einer Planänderung, weil die alten auf einer falschen Vorgabe beruhen;
     - **nur ausgewählte Varianten** weiterentwickeln oder neu bauen, mit neuen Kriterien;
     - **neue Varianten** mit neuen Vorgaben.
   - Die Runde steht vor dem Start in der plan.md.
7. **Varianten parallel implementieren (git-agent, dann implementer):**
   - Der git-agent legt je Variante einen Git-Worktree und einen Branch `feature/F<n>-<slug>-r<k>-<x>` an, wobei `k` die Runde und `x` die Variante ist.
   - Eine weiterentwickelte Variante zweigt von ihrem bisherigen Branch ab, eine neue von der Basis der Runde. Die Basis-Commits mit neuen Tests werden vorher in den Branch gemergt.
   - Der Orchestrator startet je Variante einen implementer, mit Worktree, Branch und Vorgabe.
   - Jeder Worktree hat ein eigenes `.venv` (`uv sync`). Die E2E-Tests starten den Server auf einem freien Port, deshalb stören sich parallele Läufe nicht.
   - **Bestätigte Tests sind tabu.** Hält ein Agent einen Test für falsch, bricht er ab und meldet es. Der Fall geht zurück an Gate 2.
   - Jeder Agent arbeitet Schritt für Schritt bis grün und committet je Schritt. Am Ende sind `pytest`, `pytest e2e`, `ruff` und `pyright` grün.
   - Es gelten die [Abbruchbedingungen](#abbruchbedingungen): 3 Versuche je Test, 10 Versuche insgesamt, 30 Minuten je Variante.
8. **Vergleich:** Der Orchestrator prüft die Ergebnisse der Agenten selbst nach und übernimmt nicht nur ihre Berichte: Tests unverändert, alle Checks grün. Abgebrochene Varianten kommen mit ihrem Abbruchgrund in den Vergleich, aber nicht in den UI-Test. Dann stellt er die Varianten in einer Tabelle nebeneinander:
   - Tests, Lint und Typen
   - Größe des Diffs
   - Ansatz, Lesbarkeit und Abweichungen vom Plan
   - die Bilder der Prüffälle nebeneinander
   - eine Empfehlung mit Begründung
9. **UI-Test:** Der Orchestrator startet jede Variante aus ihrem Worktree auf einem eigenen Port: A auf 8001, B auf 8002 und so weiter. Der Mensch probiert sie im Browser nebeneinander aus, mit denselben Eingaben. Gestartet wird je Worktree so:

   ```powershell
   $env:MEME_PORT = "8001"; uv run python -m meme_generator
   ```

   Die Server laufen, bis Gate 3 entschieden ist.
10. **🛑 Gate 3:** Der Mensch entscheidet, und Entscheidung und Grund stehen in der plan.md.
    - **Gute Implementierung gefunden:** weiter mit Schritt 11. Kleine Wünsche wie ein anderer Wortlaut der Meldung werden dabei direkt umgesetzt, wenn die bestätigten Tests unverändert bleiben.
    - **Neue Runde:** Die Art der Befunde bestimmt, wo die Runde einsteigt.

      | Befund | Einstieg | Beispiel |
      | ------ | -------- | -------- |
      | Anforderung falsch verstanden | Schritt 2, Plan anpassen, dann Gate 1 | „Lange Wörter sollen doch umbrechen.“ |
      | Fehler, den kein Test abdeckt | Schritt 4, zuerst ein Test, der den Fehler zeigt, dann Gate 2 | Text ragt bei sehr breiten Bildern über den Rand. |
      | Nur neue Kriterien oder Wünsche | Schritt 6, Runde festlegen | „Eine Variante mit weniger Code“ |

      In jedem Fall legt der Mensch fest, welche Varianten in die neue Runde gehen. Das können alle sein, eine Auswahl oder neue.
    - **Alle Varianten abgebrochen:** Es gibt keine Auswahl. Der Orchestrator ordnet die Abbruchgründe ein und führt zurück an Gate 1 oder Gate 2, siehe [Abbruchbedingungen](#abbruchbedingungen).
    - **Nach 3 Runden ohne übernommene Variante:** Der Orchestrator empfiehlt ausdrücklich, Plan oder Ticket zu überdenken. Die Entscheidung bleibt beim Menschen.
11. **Abschluss:**
    - Der Orchestrator stoppt die Server.
    - Der git-agent mergt die gewählte Variante in den Ticket-Branch und räumt die Worktrees auf.
    - Der Orchestrator aktualisiert die README, nimmt E2E-Tests und Video auf und prüft die Definition of Done.
    - Der git-agent pusht den Ticket-Branch in den Fork und erstellt einen Pull Request nach `main`, im Fork. Varianten-Branches pusht er nur auf Wunsch.
12. **🛑 Gate 4:** Der Mensch prüft den Pull Request, also den Diff von Code, Tests und plan.md.
    - **Freigegeben:** Der Mensch mergt selbst, oder der git-agent mergt im Auftrag und aktualisiert `main` lokal.
    - **Änderungen nötig:** Die Befunde werden eingeordnet wie an Gate 3 und steigen am passenden Schritt ein. Der Pull Request bleibt offen und wird durch neue Commits aktualisiert.

## Abbruchbedingungen

Ein Abbruch ist ein Ergebnis, kein Fehlschlag. Er zeigt, ob die Vorgabe einer Variante realistisch ist oder ob Plan oder Tests nicht stimmen.

**Was als Versuch zählt:** eine Codeänderung mit anschließendem Testlauf, nach dem
- der angestrebte Test immer noch rot ist, oder
- ein vorher grüner Test rot geworden ist.

Testläufe zum reinen Erkunden, ohne Codeänderung, zählen nicht.

| Ebene | Bedingung | Fängt ab | Folge |
| ----- | --------- | -------- | ----- |
| implementer | **3 Versuche hintereinander** am selben Test, ohne dass er grün wird | Der Agent ist festgefahren. | Der Agent hört auf (siehe unten). |
| implementer | **10 Versuche insgesamt** in der Variante | Hin und her: Ein Fix macht einen anderen Test rot. | Der Agent hört auf. |
| implementer | Grün würde nur, wenn **Tests, Schnittstelle oder Variantenvorgabe** verletzt würden. | Die Vorgabe ist nicht einhaltbar. | sofortiger Abbruch mit Begründung |
| implementer | **30 Minuten** je Variante | Ausufern, Nebenuntersuchungen, hängende Befehle | Der Orchestrator stoppt den Agenten hart. |
| Runde | Eine Variante bricht ab. | – | Sie kommt mit Abbruchgrund in den Vergleich, nicht in den UI-Test. |
| Runde | **Alle Varianten** brechen ab. | Wahrscheinlich stimmen Plan oder Tests nicht. | Die Abbruchgründe werden eingeordnet, dann geht es zurück an Gate 1 oder Gate 2. Gate 3 entfällt. |
| Ticket | **3 Runden** ohne übernommene Variante | Das Ticket ist zu groß oder unklar. | An Gate 3 empfiehlt der Orchestrator, Plan oder Ticket zu überdenken, zum Beispiel aufzuteilen. |

**Wenn der implementer aufhört:**
- Er committet den Zwischenstand als `wip(F<n>-r<k>-<x>): …`.
- Er meldet „abgebrochen“, mit
  - der Bedingung, die gegriffen hat,
  - der Zahl der Versuche,
  - dem betroffenen Test,
  - den versuchten Ansätzen,
  - seiner Vermutung, woran es liegt.

**Verbindlichkeit:**
- Die beiden Versuchsgrenzen sind **weich**. Der Agent zählt selbst und nennt die Zahl im Bericht.
- Das Zeitbudget ist **hart**. Der Orchestrator setzt es von außen durch und prüft danach den Stand auf dem Branch.
- Die Versuchsgrenzen sorgen dafür, dass der Agent früh und mit Begründung aufhört. Das Zeitbudget ist das Sicherheitsnetz dahinter.

Die Werte sind Startwerte. Passen sie bei einem Ticket nicht, legt sie der Mensch an Gate 3 für die nächste Runde neu fest. Das kommt in die plan.md unter der Runde.

## Definition of Done

- Jedes Akzeptanzkriterium und jeder Prüffall ist durch einen Test abgedeckt. Jeder Fehler, der beim UI-Test gefunden wurde, ebenfalls.
- Grün sind: `uv run pytest`, `uv run pytest e2e`, `uv run ruff check .`, `uv run ruff format --check .`, `uv run pyright`.
- Die README beschreibt das neue Verhalten (Abschnitt „Was der Dienst kann“).
- Die plan.md ist abgehakt, mit allen Runden, der gewählten Variante und dem Status „fertig“.
- Der Stand ist in den Fork gepusht, und der Pull Request nach `main` ist an Gate 4 freigegeben und gemergt.

## Commits

- Nach Gate 1: `docs(F<n>): Plan`
- Nach Gate 2: `test(F<n>): …`
- In den Varianten: `feat(F<n>-r<k>-<x>): …` oder `refactor(F<n>-r<k>-<x>): …`; Zwischenstand bei Abbruch: `wip(F<n>-r<k>-<x>): …`
- Nach Gate 3: Merge der Variante, danach `docs(F<n>): README`
- Planänderung nach erneutem Gate 1: `docs(F<n>): Plan – <was> geändert: <warum>`, zum Beispiel `docs(F3): Plan – A8 geändert: lange Wörter brechen mit Bindestrich um (Befund Runde 1)`

## Die plan.md pflegen

Die Varianten-Agenten lesen die plan.md als Auftrag. Überholte Informationen darin kosten Kontext und können dazu führen, dass ein Agent eine alte Fassung umsetzt. Deshalb:

1. **Die plan.md enthält nur den gültigen Stand.**
   - Wird eine Annahme, die Schnittstelle oder die Testliste geändert, wird der alte Text ersetzt.
   - Es gibt keine durchgestrichenen oder als „ersetzt“ markierten Fassungen.
2. **Jede Änderung am Vertragsteil (Annahmen, Schnittstelle, Testliste) ist ein eigener Commit nach dem Gate, mit Begründung.**
   - Die Historie liegt in Git, nicht in der Datei: `git log -p docs/plans/F<n>-<slug>.md`.
   - Im Review zeigt der Diff des Pull Requests, was sich geändert hat.
   - Still ändern ist tabu, also ohne Gate oder vermischt mit anderen Änderungen in einem Commit.
3. **Das Protokoll bleibt knapp.**
   - Je Runde stehen dort nur die Varianten mit ihren Vorgaben, das Ergebnis in wenigen Zeilen, die Befunde und die Entscheidung an Gate 3.
   - Ausführliche Vergleiche gehören in die Antwort an Gate 3 oder in den Pull Request.

## Prozess reparieren

Passt ein Schritt nicht zum Ticket, darf der Prozess angepasst werden, aber so wenig wie möglich. Jede Abweichung steht in der plan.md unter „Abweichungen vom Prozess“. Wiederkehrende Abweichungen fließen in dieses Dokument zurück.
