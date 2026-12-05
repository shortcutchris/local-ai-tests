# Sollwerte · Interaktive 3D-Windkraft-Gondel (`three.js`)

100 % neutrales Industrie-/Energie-Erklärmodell, direkt im Browser drehbar.

## 5-Punkte-Formel (`check.py` mit Chrome/Playwright + WebGL)

1. **HTML-Gerüst & three.js + OrbitControls:** `<!doctype html>`, exakte Importmap, `OrbitControls` eingebunden.
2. **3D-Canvas rendert real (nicht leer/einfarbig):** `<canvas>` hat Breite/Höhe ≥ 400 px und mindestens 12 verschiedene Farbwerte im Screenshot.
3. **Bauteile & Legende:** Deutsche Legende benennt Turm, Gondel, Rotor/Blätter, Getriebe und Generator.
4. **Interaktive Bedienelemente:** Button `Schnittansicht` (klickbar) und Wind-Schieberegler (`<input type="range">`) vorhanden und funktional.
5. **Fehlerfreier Lauf:** `0` JavaScript-/Page-/Konsolenfehler beim Laden und nach Klick auf Schnittansicht.
