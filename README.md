# Local AI Tests

Nachbaubare Tests für lokal betriebene Sprachmodelle — die Mess-Werkstatt des
LinkedIn-Newsletters **„Local AI — KI, die das Haus nicht verlässt"** von Christian Hubmann.

> Ein Benchmark, den Du nicht nachbauen kannst, ist eine Meinung mit Nachkommastellen.

Hier liegen alle Aufgaben-Prompts, Prüfskripte, Roh-Logs und Ergebnisse aus den Ausgaben der
Reihe. Jeder Wert, der im Newsletter steht, lässt sich mit diesem Repo auf eigener Hardware
nachmessen.

## Die Prinzipien

1. **Mittelstands-Aufgaben, keine Schaustücke.** Getestet wird, was ein Betrieb wirklich
   braucht: eine Geschäftsinfo bauen, ein PDF besprechen, ein Angebot kalkulieren — keine
   Browser-Spiele, keine Physik-Demos.
2. **Bilderfrei.** Reine Textmodelle liefern keine Fotos; die Aufgaben sind so gewählt, dass
   das Ergebnis ohne Bilder überzeugt (Dokumente, Tabellen, Typografie).
3. **Harte Prüfung statt Geschmacksurteil.** Jede Aufgabe hat feste Sollwerte und eine kleine
   Punkteformel. Ein Prüfskript zählt nach, ein Mensch liest gegen.
4. **Alles offen.** Prompts wörtlich, Logs ungekürzt, auch die Fehlschläge.

## Struktur

| Ordner | Inhalt |
|---|---|
| `aufgaben/` | ein Paket pro Testaufgabe: Prompt (wörtlich), Sollwerte, Prüfskript |
| `harness/` | Mess-Infrastruktur: Ladezeit, Token/s, Agent-Lauf über [DeepSeek Harness](https://github.com/deepseek-ai/deepseek-harness) + LM Studio |
| `ergebnisse/` | ein Ordner pro Messlauf: Ergebnis-JSONs, Session-Logs, erzeugte Artefakte |
| `BEWERTUNG.md` | die Punkteformeln und Messdimensionen |

Pro Newsletter-Ausgabe wird der Stand getaggt (z. B. `ausgabe-02`), damit nachvollziehbar
bleibt, mit welchem Skript-Stand gemessen wurde.

## Nachbauen (Kurzfassung)

Voraussetzungen: [LM Studio](https://lmstudio.ai) mit geladenem Modell, Node.js ≥ 22.19,
Python 3.

```sh
# Modell bereitstellen
lms server start
lms load qwen/qwen3.6-35b-a3b --yes --context-length 32768

# kompletter Messlauf (Ladezeit, 500-Token-Durchsatz, Agent-Datei-Task)
python3 harness/messen.py "qwen/qwen3.6-35b-a3b" "$PWD/harness/lokal-qwen36.yml" "qwen36"

# Geschäftsinfo-Benchmark + Bewertung
python3 harness/bench-bericht.py "qwen/qwen3.6-35b-a3b" "$PWD/harness/lokal-qwen36.yml" "qwen36"
python3 aufgaben/geschaeftsinfo/check.py
```

Für andere Modelle eine der `harness/lokal-*.yml` kopieren und die Modell-ID anpassen.

## Interaktive Benchmark-Seite (GitHub Pages)

👉 **Live-Showcase mit drehbaren 3D-Modellen & klickbaren Web-Apps:** https://shortcutchris.github.io/local-ai-tests/

## Sonder-Benchmark 05.12.2026: Qwen4-35B-A3B vs. Qwen3.8-27B (24 GB VRAM & 64 GB Apple Silicon)

Identische Prompts, identisches **Ollama `0.40.21`**, `temperature: 0`, Denkstufe fair **`think: "medium"`** auf allen 5 Aufgaben (Durchsatz & Kontext bei `think: false`). Zwei neue neutrale visuelle Aufgaben (`aufgaben/skizze-zu-app/` und `aufgaben/3d-windkraft-gondel/`) plus die drei Klassiker (`geschaeftsinfo`, `angebotskalkulator`, `pdf-gespraech` über Vision). Vorab-Erwartung eingefroren in `ergebnisse/2026-12-05-qwen4-vs-qwen38/erwartung.json`, Gegenlese in `gegenlese.json`.

| Lauf | Maschine | Speicher | Ø Coding | 20k Lesen | 62k Schreiben | Summe 5 Aufg. | Score (Gegenlese) |
|---|---|---|---|---|---|---|---|
| **Qwen4-35B-A3B** (`q4_K_M`) | Hetzner GEX45 (24 GB VRAM) | 20,1 / 34,2 GB | **76,7 tok/s** | **1.434 tok/s** | **57,8 tok/s** | **274,0 s** | **24 / 24** |
| **Qwen3.8-27B** (`Q4_K_M`) | Hetzner GEX45 (24 GB VRAM) | 16,7 GB (100 %) | 64,2 tok/s | 798 tok/s | 16,5 tok/s *(VRAM-Kliff)* | 315,2 s | 24 / 24 |
| **Qwen4-35B-A3B** (`nvfp4` MLX) | Mac Studio M1 Ultra (64 GB) | 24,5 GB (100 %) | **57,8 tok/s** | **803 tok/s** *(42k: 1.099)* | — | **373,2 s** | **24 / 24** |
| **Qwen3.8-27B** (`Q4_K_M`) | Mac Studio M1 Ultra (64 GB) | 18,6 GB (100 %) | 50,1 tok/s | 261 tok/s *(42k: 287)* | — | 752,1 s | 22 / 24 *(3D-Abbruch bei 400 s)* |

Details, Roh-Logs, Screenshots & Live-HTML-Demos: `ergebnisse/2026-12-05-qwen4-vs-qwen38/` und `docs/`.

## Bisherige Ergebnisse

**Ausgabe 2 (20.–21.08.2026, MacBook Pro M4 Max 128 GB, dsh 0.1.0-rc.7, alle Modelle 4-Bit):**

| Modell | Bauart | Token/s | Datei-Task | Geschäftsinfo | PDF-Gespräch |
|---|---|---|---|---|---|
| Qwen3.6-35B-A3B | MoE, ~3 Mrd. aktiv | 83,5 | 14 s | 4/5 · 62 s | 4/4 · 26 s |
| Qwen3.8-27B (UD-Q4_K_M) | dicht | 18,7 | 112 s | 5/5 · 16,5 min | — |
| Gemma-4-31B | dicht | 7,1 | 130 s | 4/5 · 10 min | — |

**Benchmark Angebotskalkulator (21.08.2026, alle drei Modelle, Playwright-Live-Prüfung):**

| Modell | Punkte | Turn-Dauer | Log-Einträge |
|---|---|---|---|
| Qwen3.6-35B-A3B (MoE) | 5/5 | 61 s | 77 |
| Qwen3.8-27B | 5/5 | 19,5 min | 2.720 |
| Gemma-4-31B | 5/5 | 13,3 min | 746 |

Alle drei rechnen die Startsummen (5.000,00 / 950,00 / 5.950,00 €) und die Live-Neuberechnung
nach Mengenänderung korrekt — der Unterschied ist erneut das Tempo. HTML-Reports mit
Gegenlese-Urteil und eingebettetem Artefakt: `ergebnisse/2026-08-21-lauf-angebotskalkulator/`.

Details, Abzüge und Roh-Logs: `ergebnisse/2026-08-20-ausgabe-02/` ·
Newsletter-Ausgabe: [LinkedIn-Post zur Ausgabe 2](https://www.linkedin.com/feed/update/urn:li:ugcPost:7496489808131715072/)

## Mitmachen

Eigene Messwerte, neue Mittelstands-Aufgaben, Korrekturen: gern als Issue oder Pull Request.
Korrekturen werden öffentlich eingearbeitet.

## Lizenz

MIT. Alle Dokumente in `aufgaben/` (Rechnungen, Geschäftsberichte) sind **fiktiv** — Firmen,
Zahlen und Ereignisse sind erfunden und dienen ausschließlich dem Testen.
