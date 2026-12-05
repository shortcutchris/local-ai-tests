# Sollwerte · Skizze zu App (`Werkstatt Eiche & Sohn — Auftragsboard`)

Fiktive Schreinerei, 100 % neutral, alle Inhalte kommen ausschließlich aus `skizze-werkstatt.png`.

## 5-Punkte-Formel (`check.py` mit Chrome/Playwright)

1. **HTML-Gerüst & alle 4 Skizzen-Aufträge übernommen:** `A-204` (Bäckerei Lindner / CNC-Fräse), `A-205` (Praxis Dr. Berg / Bankraum), `A-206` (Familie Kern / Lackierkabine), `A-207` (Hotel Sonnenhof / CNC-Fräse).
2. **Live-Filter & Suche:** Suchfeld (z. B. `Lindner`) oder Filter-Button (`Fertigung`) blendet sichtbar Zeilen aus.
3. **Live-Statuswechsel oder Neuanlage:** Klick auf Status-Button ändert den Status-Text in der Zeile (und aktualisiert KPIs) oder `+ Neuer Auftrag` öffnet Formular.
4. **Fehlerfrei & Mobil-Grundlagen:** `0` JavaScript-/Konsolenfehler, `viewport`-Meta, responsives CSS.
5. **Selbstständig:** Keine externen `http(s)://`-Ressourcen und keine `<img>`-Tags.
