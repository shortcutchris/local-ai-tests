# Bewertung — die kleinen Formeln

**Das Rollenmodell:** Geprüft wird von außen. Ein Agent (z. B. Claude Code) ist der
Prüfer — er steuert das lokale Modell als Werkzeug über LM Studio + dsh, stellt die Aufgabe
und urteilt. Der Prüfling sieht nur den Aufgaben-Prompt, nie die Sollwerte, und bewertet
sich nie selbst.

Jede Aufgabe wird mit wenigen, harten Kriterien bewertet (Punkte + Zeit), nie mit einem
Geschmacksurteil. Automatische Prüfungen werden immer von Hand gegengelesen — Prüfskripte
können sich irren (dokumentierter Fall: „Gesamt: 14" wurde zunächst nicht als „14 Aufträge"
erkannt).

## Aufgabe: Datei-Task (Basisprüfung der Agent-Kette)

Auftrag: „Lege eine Datei beweis.txt mit der Zeile 'lokal erzeugt' an und lies sie wieder ein."

Gemessen wird: Wallclock end-to-end, Turn-Dauer aus dem Session-Log (turn/start → turn/end),
Zahl der Log-Einträge, Tool-Calls. Bestanden, wenn die Datei existiert und korrekt gelesen wurde.

## Aufgabe: Geschäftsinfo (5 Punkte)

1. Seite vorhanden, sauberes Gerüst (doctype + schließendes html)
2. Alle 8 vorgegebenen Zahlen exakt übernommen
3. Alle 3 berechneten Werte korrekt: 264.200 € · 17.800 € · −3,8 %
4. Mobil-Grundlagen: viewport-Meta und responsives CSS
5. Selbstständig: keine externen Ressourcen, keine Bilder

## Aufgabe: PDF-Gespräch (4 Fragen)

1. Zusammenfassung deckt die Kernzahlen ohne Erfindung
2. Umsatzentwicklung exakt: +75.000 € auf 1.043.000 €, +7,7 %
3. Detail von Seite 2: Absauganlage, März, 11.400 €
4. **Fangfrage** („Übernahme der Schreinerei Müller") korrekt verneint — nichts erfinden

## Messdimensionen (zusätzlich zu Punkten und Zeit)

- **Kontext-Degradation:** Token/s bei 0 / 20k / 60k Kontext
- **Prompt-Struktur** als Variable: basic vs. „Plan → Bauen → selbst prüfen"
- **Thinking** an/aus, **Quantisierung** 4- vs. 8-Bit
- Immer notieren: Maschine, Engine, Quantisierung, Harness-Version, Datum

Agent-Läufe streuen (gleicher Lauf: 7,6 s am einen Tag, 14 s am nächsten) — Einzelwerte sind
Momentaufnahmen, keine Ranglisten-Wahrheiten.
