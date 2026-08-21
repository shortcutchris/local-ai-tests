# Sollwerte Angebotskalkulator

Vorbefüllte Positionen: Esstisch 1 × 2.450 € · Stühle 6 × 385 € · Lieferung/Montage 1 × 240 €

Beim Laden (bewusst glatte Zahlen):
- Zwischensumme netto: 2.450 + 2.310 + 240 = **5.000,00 €**
- Mehrwertsteuer 19 %: **950,00 €**
- Gesamtbetrag brutto: **5.950,00 €**

Live-Neuberechnung (Prüfschritt per Playwright): Stühle-Menge 6 → 8 ändern:
- Zwischensumme: **5.770,00 €** · MwSt: **1.096,30 €** · Brutto: **6.866,30 €**

Fünf-Punkte-Formel in check.py: Gerüst+Positionen · Startsummen korrekt gerendert ·
Live-Neuberechnung korrekt · mobil-tauglich · selbstständig (keine externen Ressourcen/Bilder).
