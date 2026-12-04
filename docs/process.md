# Prozess: Tickets umsetzen

So setzen Mensch und Agent ein Ticket (Issue F1–F10) um. Der Prozess gilt für jedes Ticket.

Tickets gelten als refined: Der Agent stellt keine fachlichen Rückfragen. Seine Annahmen schreibt er in die plan.md. Der Mensch greift an drei Gates ein: Er bestätigt den Plan, er bestätigt die Tests, und er wählt eine von mehreren parallel entstandenen Implementierungen.

```mermaid
flowchart TD
  A[Issue lesen] --> B["plan.md erstellen<br/>docs/plans/F&lt;n&gt;-&lt;slug&gt;.md"]
  B --> G1{{"🛑 Gate 1: Mensch bestätigt plan.md"}}
  G1 -- Änderungen --> B
  G1 -- ok --> C["Alle Tests aus der Testliste schreiben<br/>laufen rot, aus dem richtigen Grund"]
  C --> G2{{"🛑 Gate 2: Mensch bestätigt Tests"}}
  G2 -- Änderungen --> C
  G2 -- "ok: Commit = gemeinsame Basis" --> P(("parallel"))
  P --> VA["Variante A<br/>eigener Agent, Worktree, Branch"]
  P --> VB["Variante B<br/>eigener Agent, Worktree, Branch"]
  P --> VC["Variante C<br/>eigener Agent, Worktree, Branch"]
  VA --> V["Vergleich: Tests, Lint, Typen,<br/>Diff, Lesbarkeit, Bilder der Prüffälle"]
  VB --> V
  VC --> V
  V --> UI["UI-Vergleich: A :8001, B :8002, C :8003<br/>Mensch probiert im Browser aus"]
  UI --> G3{{"🛑 Gate 3: Mensch wählt Variante"}}
  G3 --> F["Merge, README, E2E und Video,<br/>Definition of Done"]
  F --> H[Push in den Fork, Zusammenfassung]
```

## Phasen

1. **Issue lesen:** `gh issue view <n> -R BoP-haeger/meme-generator-kata` oder GitHub-MCP. Branch `feature/F<n>-<slug>` von `main` anlegen.
2. **plan.md erstellen** unter `docs/plans/F<n>-<slug>.md` mit diesen Abschnitten:
   - Link zum Issue. Die Akzeptanzkriterien werden nicht kopiert.
   - **Annahmen und Entscheidungen**, jeweils mit kurzer Begründung. Mehrdeutige Stellen entscheidet der Agent selbst.
   - **Schnittstelle**: Funktionen, Typen und Fehlercodes, gegen die die Tests laufen. Alle Varianten müssen sie einhalten.
   - **Testliste**: Verhalten → Testebene (Unit, API, E2E). Jedes Akzeptanzkriterium und jeder Prüffall ist mindestens einem Test zugeordnet.
   - **Varianten**: welcher Ansatz für A, B und C vorgegeben ist. Die Varianten unterscheiden sich bewusst, sonst lohnt der Vergleich nicht.
   - **Status** für den Wiedereinstieg und **Abweichungen vom Prozess**.
3. **🛑 Gate 1:** Der Mensch bestätigt die plan.md oder fordert Änderungen an. Danach: Commit.
4. **Tests schreiben:** alle Tests aus der Testliste, nur gegen die Schnittstelle. Sie laufen rot, und zwar aus dem richtigen Grund, nämlich weil Verhalten fehlt. Ein Tippfehler im Test zählt nicht. Der Agent zeigt eine Übersicht: Test → Akzeptanzkriterium.
5. **🛑 Gate 2:** Der Mensch bestätigt die Tests. Danach: Commit. Dieser Commit ist die **gemeinsame Basis** aller Varianten.
6. **Varianten parallel implementieren:**
   - Jede Variante hat einen eigenen Agenten, einen eigenen Git-Worktree und einen Branch `feature/F<n>-<slug>-<a|b|c>`, abgezweigt von der Basis.
   - Jeder Worktree hat ein eigenes `.venv` (`uv sync`). Die E2E-Tests starten den Server auf einem freien Port, deshalb stören sich parallele Läufe nicht.
   - **Bestätigte Tests sind tabu.** Hält ein Agent einen Test für falsch, bricht er ab und meldet es. Der Fall geht zurück an Gate 2.
   - Jeder Agent arbeitet Schritt für Schritt bis grün und committet je Schritt. Am Ende sind `pytest`, `pytest e2e`, `ruff` und `pyright` grün.
7. **Vergleich:** Der Agent stellt die Varianten in einer Tabelle nebeneinander:
   - Tests, Lint und Typen
   - Größe des Diffs
   - Lesbarkeit und Abweichungen vom Plan
   - die Bilder der Prüffälle nebeneinander
   - eine Empfehlung mit Begründung

   **UI-Vergleich:** Der Agent startet jede Variante aus ihrem Worktree auf einem eigenen Port: A auf 8001, B auf 8002, C auf 8003. Der Mensch probiert sie im Browser nebeneinander aus, mit demselben Bild und demselben Text. Gestartet wird je Worktree so:

   ```powershell
   $env:MEME_PORT = "8001"; uv run python -m meme_generator
   ```

   Die Server laufen, bis Gate 3 entschieden ist. Danach beendet der Agent sie.
8. **🛑 Gate 3:** Der Mensch wählt eine Variante. Wahl und Grund stehen in der plan.md.
9. **Abschluss:**
   - Die gewählte Variante in den Ticket-Branch mergen.
   - README aktualisieren, E2E-Tests und Video, Definition of Done prüfen.
   - In den Fork pushen. Die anderen Varianten-Branches werden auf Wunsch mitgepusht, zur Dokumentation.
   - Worktrees aufräumen.

## Definition of Done

- Jedes Akzeptanzkriterium und jeder Prüffall ist durch einen Test abgedeckt.
- Grün sind: `uv run pytest`, `uv run pytest e2e`, `uv run ruff check .`, `uv run ruff format --check .`, `uv run pyright`.
- Die README beschreibt das neue Verhalten (Abschnitt „Was der Dienst kann“).
- Die plan.md ist abgehakt, mit gewählter Variante und Status „fertig“.
- Der Stand ist in den Fork gepusht.

## Commits

- Nach Gate 1: `docs(F<n>): Plan`
- Nach Gate 2: `test(F<n>): …`
- In den Varianten: `feat(F<n>): …` oder `refactor(F<n>): …`
- Nach Gate 3: Merge der Variante, danach `docs(F<n>): README`

## Prozess reparieren

Passt ein Schritt nicht zum Ticket, darf der Prozess angepasst werden, aber so wenig wie möglich. Jede Abweichung steht in der plan.md unter „Abweichungen vom Prozess“. Wiederkehrende Abweichungen fließen in dieses Dokument zurück.
