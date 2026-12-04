# F3 Lange Captions

Issue: [BoP-haeger/meme-generator-kata#3](https://github.com/BoP-haeger/meme-generator-kata/issues/3).
Prozess: [`docs/process.md`](../process.md).

## Annahmen und Entscheidungen

| # | Entscheidung | Begründung |
| - | ------------ | ---------- |
| A1 | Startgröße `max(14, h // 10)`, das ist das bestehende `initial_font_size` | „etwa 1/10 der Bildhöhe“ |
| A2 | Untergrenze `max(14, h // 30)` | „etwa 1/30, mindestens 14 px“ |
| A3 | Maximale Zeilenbreite `0.9 × Bildbreite`, gemessen inklusive Outline (`stroke_width`) | Die Outline gehört sichtbar zum Text und darf nicht über den Rand laufen. |
| A4 | Maximale Blockhöhe `h // 4`, gemessen inklusive Outline und Zeilenabstand | „höher als etwa 1/4 des Bilds“ |
| A5 | Gewählt wird die größte Schriftgröße zwischen Untergrenze und Startgröße, bei der der Block passt. Wie sie gefunden wird, bleibt den Varianten überlassen. | Das Ergebnis ist eindeutig und lässt sich unabhängig von der Variante testen. |
| A6 | Top text und Bottom text werden unabhängig eingepasst und können verschiedene Größen haben. | Steht im Ticket. |
| A7 | Umbruch nur an Leerzeichen. Mehrere Leerzeichen zählen wie eines. Gemessen und zurückgegeben wird der Text in Großbuchstaben, so wie er gezeichnet wird. | „an Wortgrenzen“. Großbuchstaben sind breiter. |
| A8 | Ein Wort, das breiter ist als eine Zeile, wird **nicht** innerhalb des Worts umgebrochen. Die Schrift wird kleiner. Passt das Wort auch bei der Untergrenze nicht, kommt 422. | „nie stillschweigend abgeschnitten“ und „passt nicht → 422“. Ein Umbruch mitten im Wort steht nicht im Ticket. |
| A9 | 422 als `{"error": "caption_too_long", "message": "…"}`. Die Meldung nennt, welcher Text nicht passt (Top text oder Bottom text). | Bestehendes Fehlerformat (`_error` in `app.py`). Der Benutzer weiß dann, was er kürzen muss. |
| A10 | Beide Texte werden eingepasst, bevor gezeichnet wird. | Schlägt einer fehl, entsteht kein halbes Meme. |
| A11 | Die Seite braucht voraussichtlich keine Änderung, denn `errorMessage()` in `index.html` zeigt `message` bereits an. Der E2E-Test belegt das. | Kleinste Änderung |

Gemessen mit Anton: 60 × „A“ ist bei 14 px 420 px breit. Daraus folgt:
- Auf 400 × 400 (maximale Zeilenbreite 360 px, Untergrenze 14 px) passt ein 60-Zeichen-Wort **nicht**, das ergibt 422.
- Auf 800 × 600 (maximale Zeilenbreite 720 px, Untergrenze 20 px) passt es verkleinert.

## Schnittstelle (für alle Varianten verbindlich)

`src/meme_generator/fitting.py`:

```python
def initial_font_size(image_height: int) -> int: ...  # bestehend
def min_font_size(image_height: int) -> int: ...  # max(14, h // 30)
def stroke_width(font_size: int) -> int: ...  # bestehend


class CaptionTooLong(Exception):
    """Der Text passt auch bei der Untergrenze nicht."""


@dataclass(frozen=True)
class FittedCaption:
    lines: tuple[str, ...]  # Großbuchstaben, ohne führende/folgende Leerzeichen
    size: int  # Schriftgröße in px


def fit_caption(
    text: str,
    image_width: int,
    image_height: int,
    font_for_size: Callable[[int], ImageFont.FreeTypeFont],
) -> FittedCaption: ...  # wirft CaptionTooLong
```

`src/meme_generator/rendering.py`:
- `render_caption(frame, top_text, bottom_text)` behält seine Signatur.
- Passt ein Text nicht, wirft die Funktion `CaptionTooLong`. Das Attribut `field` ist dabei `"top_text"` oder `"bottom_text"`.

`POST /memes`: Passt ein Text nicht, antwortet die API mit 422 und `{"error": "caption_too_long", "message": "Top text is too long …"}` bzw. „Bottom text …“.

## Testliste

Unit, `tests/test_fitting.py` (`fit_caption` mit dem echten Font):

- [ ] T1 Ein kurzer Text bekommt die Startgröße 1/10 und eine Zeile (AK 1).
- [ ] T2 Ein langer Text bricht an Wortgrenzen um:
  - Jede Zeile ist inklusive Outline ≤ 90 % der Breite.
  - `" ".join(lines)` ergibt `" ".join(text.upper().split())`, also fehlt kein Wort und keines ist geteilt (AK 2, AK 5).
- [ ] T3 Bei zu vielen Zeilen ist die Schrift kleiner als die Startgröße und ≥ Untergrenze (AK 3).
- [ ] T4 Kein unnötiges Verkleinern: Ein Text, der umbrochen schon bei der Startgröße in das Viertel passt, behält die Startgröße und hat mehr als eine Zeile (A5).
- [ ] T5 Ein Text, der bei der Untergrenze nicht passt, ergibt `CaptionTooLong` (AK 4).
- [ ] T6 Prüffall: 150 Zeichen auf 400 × 400 passen, alle Wörter sind vorhanden.
- [ ] T7 Prüffall: Ein 60-Zeichen-Wort auf 400 × 400 ergibt `CaptionTooLong` (AK 4, AK 5).
- [ ] T8 Ein 60-Zeichen-Wort auf 800 × 600 passt verkleinert als eine ungeteilte Zeile (AK 5, A8).

Unit, `tests/test_rendering.py` (`render_caption`, ausgewertet über die geänderten Pixel):

- [ ] T9 Ein langer Top text und ein langer Bottom text verändern keine Pixel außerhalb der mittleren 90 % der Breite. Der Top text bleibt im oberen Viertel, der Bottom text im unteren (AK 2, AK 3).
- [ ] T10 Ein langer Top text verkleinert einen kurzen Bottom text nicht, die beiden werden unabhängig eingepasst (A6).
- [ ] T11 Passt der Bottom text nicht, wirft `render_caption` `CaptionTooLong` mit `field == "bottom_text"` (A9, A10).

API, `tests/test_app.py`:

- [ ] T12 150 Zeichen auf einem 400 × 400-JPEG ergeben 200 und ein JPEG (Prüffall).
- [ ] T13 Ein 60-Zeichen-Wort als Top text auf 400 × 400 ergibt 422, `error == "caption_too_long"`, und `message` enthält „Top text“ (AK 4, A9).

E2E, `e2e/test_meme_page.py`:

- [ ] T14 Ist der Text zu lang, zeigt die Seite die Meldung (role=alert, enthält „422“ und „Top text“) (AK 4).
- [ ] T15 Ein langer Text mit 150 Zeichen ergibt ein Meme, das die Seite anzeigt.

## Varianten

Alle Varianten setzen die Schnittstelle oben um und machen T1–T15 grün, ohne die Tests zu ändern.

| Variante | Vorgabe |
| -------- | ------- |
| A | Die Schrift wird linear kleiner: von der Startgröße abwärts in 1-px-Schritten, bis der Block passt. Umbruch greedy, also so viele Wörter je Zeile wie passen. |
| B | Die Schriftgröße wird per binärer Suche zwischen Untergrenze und Startgröße bestimmt. Umbruch greedy |
| C | Freier Ansatz mit dem Ziel „möglichst wenig und möglichst lesbarer Code“. |

### UI-Vergleich vor Gate 3

| Variante | Branch | Worktree | URL |
| -------- | ------ | -------- | --- |
| A | `feature/F3-lange-captions-a` | `../meme-generator-F3-a` | <http://127.0.0.1:8001> |
| B | `feature/F3-lange-captions-b` | `../meme-generator-F3-b` | <http://127.0.0.1:8002> |
| C | `feature/F3-lange-captions-c` | `../meme-generator-F3-c` | <http://127.0.0.1:8003> |

Vorgeschlagene Eingaben zum Ausprobieren, jeweils mit einem quadratischen und einem breiten Bild:
- ein kurzer Text
- 150 Zeichen
- ein Text, der gerade noch passt
- ein 60-Zeichen-Wort
- Top text lang und Bottom text kurz

## Implementierungsschritte (je Variante)

- [ ] S1 `fitting.py`: `min_font_size`, `CaptionTooLong`, `FittedCaption`, `fit_caption`. Ziel: T1–T8 grün.
- [ ] S2 `rendering.py`: zuerst beide Texte einpassen, dann mehrzeilig zeichnen (`multiline_text`, `align="center"`, Anker `ma`/`md`). Ziel: T9–T11 grün.
- [ ] S3 `app.py`: `CaptionTooLong` ergibt 422, plus 422 in der OpenAPI-Doku. Ziel: T12, T13 grün.
- [ ] S4 E2E T14 und T15 grün, `ruff` und `pyright` grün.

Nach Gate 3: README „Was der Dienst kann“ aktualisieren, Video aufnehmen, pushen.

## Status

- [x] Issue gelesen, Branch `feature/F3-lange-captions`
- [x] Gate 1 (plan.md): bestätigt
- [x] Gate 2 (Tests): bestätigt. Die Tests sind geschrieben und laufen rot, aus dem richtigen Grund:
  - `test_fitting.py` und `test_rendering.py` scheitern am Import, weil `CaptionTooLong`, `FittedCaption`, `fit_caption` und `min_font_size` fehlen.
  - T13 und T14 scheitern, weil die API 200 statt 422 liefert.
  - T12 und T15 sind schon grün: Heute läuft der Text über den Rand, aber es kommt ein Bild. Sie sichern den Prüffall gegen Rückschritte ab.
  - Gegenprobe mit einer Wegwerf-Referenzimplementierung in einer Kopie außerhalb des Repos: Alle 23 Unit-Tests und 5 E2E-Tests sind grün. Die Tests sind also erfüllbar.
- [x] Varianten A/B/C: Alle drei sind fertig. Je Variante 23 Unit-Tests und 5 E2E-Tests grün, `ruff` und `pyright` ohne Befund, die Tests unverändert. Das hat der Orchestrator selbst nachgeprüft, nicht nur aus den Berichten der Agenten übernommen.

  | | A: linear | B: binäre Suche | C: frei, minimal |
  | --- | --- | --- | --- |
  | Diff | +141 / −18 | +177 / −18 | +116 / −18 |
  | TEXT_150 auf 400 × 400 | 17 px, 3 Zeilen | 17 px, 3 Zeilen | 17 px, 3 Zeilen |
  | WORD_60 auf 800 × 600 | 26 px, 1 Zeile | 26 px, 1 Zeile | 26 px, 1 Zeile |
  | Zeilenabstand | 4 px, die Konstante `LINE_SPACING` gilt für Messen und Zeichnen | `size // 10`, nicht im Plan | 4 px, Pillow-Standard, nicht ausdrücklich festgelegt |

  Im UI-Vergleich (Ports 8001–8003) gab es keine sichtbaren Unterschiede.
- [x] Gate 3: **Variante A** gewählt.
  - **Gegen B:** Die binäre Suche bringt bei wenigen Dutzend Größen nichts und braucht mehr Code. Sie beruht auf einer nur gemessenen Monotonie, und der neue Zeilenabstand stand nicht im Plan.
  - **Gegen C:** C rechnet gleich wie A. A legt aber mit `LINE_SPACING` ausdrücklich fest, dass Messen und Zeichnen denselben Zeilenabstand verwenden. Darauf beruhen T4 und T9.
  - **Änderung nach der Wahl, auf Wunsch der Benutzerin:** Die Meldung bei 422 lautet jetzt „Top text is too long for this image. Please shorten it.“, entsprechend für Bottom text. Die Tests prüfen nur „Top text“ und bleiben unverändert.
- [x] Klärung beim UI-Test: Das 60-Zeichen-Wort ergibt auf 400 × 400 wie geplant 422 (A8). Es ist bei 14 px 391 px breit, erlaubt sind 360 px. Das bleibt so.
- [x] Abschluss:
  - Variante A in `feature/F3-lange-captions` gemergt, README und AGENTS.md aktualisiert.
  - Definition of Done grün: 23 Unit-Tests, 5 E2E-Tests, `ruff check`, `ruff format --check`, `pyright`.
  - Videos in `videos/` aufgenommen. Sie sind nicht versioniert.
  - Server gestoppt, Worktrees entfernt.
  - Die Branches `-a`, `-b` und `-c` bleiben lokal erhalten.
- [x] Push in den Fork: `main` und `feature/F3-lange-captions` auf https://github.com/VictoriaSchuy/meme-generator-kata. Die Varianten-Branches bleiben lokal.

## Abweichungen vom Prozess

- Bis zum Abschluss lief alles in einem lokalen Git-Repo. Der Fork wurde erst danach angelegt, und die lokalen Commits wurden vor dem Push auf seine Historie aufgesetzt, inhaltlich unverändert.
