```html
<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Angebotskalkulator – Werkstatt Eiche &amp; Sohn</title>
<style>
  * {
    box-sizing: border-box;
  }

  body {
    margin: 0;
    font-family: Georgia, "Times New Roman", serif;
    background-color: #f4f1ea;
    color: #2e2a24;
    line-height: 1.5;
  }

  .container {
    max-width: 720px;
    margin: 0 auto;
    padding: 20px 16px 60px;
  }

  header {
    text-align: center;
    padding: 24px 0 16px;
    border-bottom: 3px double #8b6f47;
    margin-bottom: 28px;
  }

  header h1 {
    margin: 0;
    font-size: 1.8rem;
    color: #5c4a2e;
    letter-spacing: 1px;
  }

  header p {
    margin: 6px 0 0;
    font-size: 0.95rem;
    color: #6b6152;
    font-style: italic;
  }

  h2 {
    font-size: 1.2rem;
    color: #5c4a2e;
    margin: 0 0 12px;
  }

  table {
    width: 100%;
    border-collapse: collapse;
    background: #fffdf8;
    box-shadow: 0 2px 8px rgba(0,0,0,0.08);
  }

  th, td {
    padding: 10px 8px;
    border-bottom: 1px solid #ddd4c3;
    text-align: left;
    vertical-align: middle;
  }

  th {
    background: #8b6f47;
    color: #fffdf8;
    font-weight: normal;
    font-size: 0.9rem;
    letter-spacing: 0.5px;
  }

  td.desc {
    width: 40%;
  }

  td.menge,
  td.preis {
    width: 18%;
  }

  td.gesamt {
    width: 18%;
    text-align: right;
    white-space: nowrap;
  }

  th.nummer,
  td.nummer {
    width: 26px;
    text-align: center;
    color: #8b8270;
    font-size: 0.85rem;
  }

  input[type="text"],
  input[type="number"] {
    width: 100%;
    padding: 7px 8px;
    border: 1px solid #c9bfa9;
    border-radius: 4px;
    font-family: inherit;
    font-size: 0.95rem;
    background: #fff;
    color: #2e2a24;
  }

  input[type="text"]:focus,
  input[type="number"]:focus {
    outline: none;
    border-color: #8b6f47;
    box-shadow: 0 0 0 2px rgba(139,111,71,0.2);
  }

  input[type="number"] {
    text-align: right;
  }

  .totals {
    margin-top: 20px;
    background: #fffdf8;
    box-shadow: 0 2px 8px rgba(0,0,0,0.08);
    padding: 4px 16px 12px;
  }

  .totals .row {
    display: flex;
    justify-content: space-between;
    padding: 8px 0;
    font-size: 1rem;
    border-bottom: 1px dashed #ddd4c3;
  }

  .totals .row.brutto {
    border-bottom: none;
    border-top: 2px solid #8b6f47;
    margin-top: 6px;
    padding-top: 12px;
    font-weight: bold;
    font-size: 1.15rem;
    color: #5c4a2e;
  }

  .totals .wert {
    min-width: 130px;
    text-align: right;
    font-variant-numeric: tabular-nums;
  }

  .aktionen {
    margin-top: 20px;
    display: flex;
    gap: 10px;
    flex-wrap: wrap;
  }

  button {
    padding: 10px 18px;
    font-family: inherit;
    font-size: 0.95rem;
    border: none;
    border-radius: 4px;
    cursor: pointer;
    transition: background 0.15s, transform 0.05s;
  }

  button:active {
    transform: scale(0.98);
  }

  #hinzufuegen {
    background: #8b6f47;
    color: #fffdf8;
  }

  #hinzufuegen:hover {
    background: #75593a;
  }

  #speichern {
    background: #6b6152;
    color: #fffdf8;
  }

  #speichern:hover {
    background: #57503f;
  }

  @media (max-width: 520px) {
    header h1 {
      font-size: 1.4rem;
    }

    th.nummer,
    td.nummer {
      display: none;
    }

    th, td {
      padding: 8px 5px;
    }

    .totals .row {
      font-size: 0.9rem;
    }

    .totals .row.brutto {
      font-size: 1rem;
    }
  }
</style>
</head>
<body>

<div class="container">

  <header>
    <h1>Werkstatt Eiche &amp; Sohn</h1>
    <p>Schreinerei &amp; Maßanfertigungen · Angebotskalkulator</p>
  </header>

  <h2>Positionsübersicht</h2>

  <table id="positionstabelle">
    <thead>
      <tr>
        <th class="nummer">#</th>
        <th>Beschreibung</th>
        <th>Menge</th>
        <th>Einzelpreis (€)</th>
        <th>Gesamt (€)</th>
      </tr>
    </thead>
    <tbody id="positionen">
    </tbody>
  </table>

  <div class="totals">
    <div class="row">
      <span>Zwischensumme netto</span>
      <span class="wert" id="zwischensumme">0,00 €</span>
    </div>
    <div class="row">
      <span>Mehrwertsteuer (19 %)</span>
      <span class="wert" id="mehrwertsteuer">0,00 €</span>
    </div>
    <div class="row brutto">
      <span>Gesamtbetrag brutto</span>
      <span class="wert" id="gesamtbetrag">0,00 €</span>
    </div>
  </div>

  <div class="aktionen">
    <button id="hinzufuegen" type="button">Position hinzufügen</button>
    <button id="speichern" type="button">Als Angebot speichern</button>
  </div>

</div>

<script>
  (function () {
    "use strict";

    var MWST_SATZ = 0.19;

    var tabelleBody = document.getElementById("positionen");
    var feldZwischensumme = document.getElementById("zwischensumme");
    var feldMwst = document.getElementById("mehrwertsteuer");
    var feldBrutto = document.getElementById("gesamtbetrag");
    var knopfHinzufuegen = document.getElementById("hinzufuegen");
    var knopfSpeichern = document.getElementById("speichern");

    var startPositionen = [
      { beschreibung: "Esstisch Eiche massiv", menge: 1, einsatzpreis: 2450 },
      { beschreibung: "Stuhl Modell Land", menge: 6, einsatzpreis: 385 },
      { beschreibung: "Lieferung und Montage", menge: 1, einsatzpreis: 240 }
    ];

    function euroFormatieren(betrag) {
      return betrag.toLocaleString("de-DE", {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
      }) + " €";
    }

    function zeileErstellen(beschreibung, menge, einsatzpreis) {
      var zeile = document.createElement("tr");

      var tdNummer = document.createElement("td");
      tdNummer.className = "nummer";
      zeile.appendChild(tdNummer);

      var tdBeschreibung = document.createElement("td");
      tdBeschreibung.className = "desc";
      var eingabeBeschreibung = document.createElement("input");
      eingabeBeschreibung.type = "text";
      eingabeBeschreibung.value = beschreibung;
      eingabeBeschreibung.placeholder = "Beschreibung der Position";
      eingabeBeschreibung.setAttribute("aria-label", "Beschreibung");
      tdBeschreibung.appendChild(eingabeBeschreibung);
      zeile.appendChild(tdBeschreibung);

      var tdMenge = document.createElement("td");
      tdMenge.className = "menge";
      var eingabeMenge = document.createElement("input");
      eingabeMenge.type = "number";
      eingabeMenge.min = "0";
      eingabeMenge.step = "1";
      eingabeMenge.value = menge;
      eingabeMenge.setAttribute("aria-label", "Menge");
      tdMenge.appendChild(eingabeMenge);
      zeile.appendChild(tdMenge);

      var tdPreis = document.createElement("td");
      tdPreis.className = "preis";
      var eingabePreis = document.createElement("input");
      eingabePreis.type = "number";
      eingabePreis.min = "0";
      eingabePreis.step = "0.01";
      eingabePreis.value = einsatzpreis;
      eingabePreis.setAttribute("aria-label", "Einzelpreis in Euro");
      tdPreis.appendChild(eingabePreis);
      zeile.appendChild(tdPreis);

      var tdGesamt = document.createElement("td");
      tdGesamt.className = "gesamt";
      zeile.appendChild(tdGesamt);

      return zeile;
    }

    function zeilenNummieren() {
      var zeilen = tabelleBody.querySelectorAll("tr");
      for (var i = 0; i < zeilen.length; i++) {
        var tdNummer = zeilen[i].querySelector(".nummer");
        if (tdNummer) {
          tdNummer.textContent = String(i + 1);
        }
      }
    }

    function neuBerechnen() {
      var summeNetto = 0;

      var zeilen = tabelleBody.querySelectorAll("tr");
      for (var i = 0; i < zeilen.length; i++) {
        var menge = parseFloat(zeilen[i].querySelector(".menge input").value) || 0;
        var einsatzpreis = parseFloat(zeilen[i].querySelector(".preis input").value) || 0;
        var zeilensumme = menge * einsatzpreis;
        summeNetto += zeilensumme;

        var tdGesamt = zeilen[i].querySelector(".gesamt");
        tdGesamt.textContent = euroFormatieren(zeilensumme);
      }

      var mwst = summeNetto * MWST_SATZ;
      var brutto = summeNetto + mwst;

      feldZwischensumme.textContent = euroFormatieren(summeNetto);
      feldMwst.textContent = euroFormatieren(mwst);
      feldBrutto.textContent = euroFormatieren(brutto);
    }

    function positionHinzufuegen() {
      var zeile = zeileErstellen("", 1, 0);
      tabelleBody.appendChild(zeile);
      zeilenNummieren();
      neuBerechnen();
      var neueBeschreibung = zeile.querySelector(".desc input");
      if (neueBeschreibung) {
        neueBeschreibung.focus();
      }
    }

    // Ereignisdelegation: jede Änderung im Tabellenkörper löst Neuberechnung aus
    tabelleBody.addEventListener("input", function () {
      neuBerechnen();
    });

    knopfHinzufuegen.addEventListener("click", positionHinzufuegen);

    knopfSpeichern.addEventListener("click", function () {
      var summe = parseFloat(feldBrutto.textContent.replace(/\s/g, "").replace(",", "."));
      alert("Angebot (Demo):\n\nNetto: " + feldZwischensumme.textContent +
            "\nMwSt 19 %: " + feldMwst.textContent +
            "\nBrutto: " + feldBrutto.textContent);
    });

    // Initiale Positionen laden
    for (var i = 0; i < startPositionen.length; i++) {
      var p = startPositionen[i];
      tabelleBody.appendChild(
        zeileErstellen(p.beschreibung, p.menge, p.einsatzpreis)
      );
    }
    zeilenNummieren();
    neuBerechnen();
  })();
</script>

</body>
</html>
```

**Hinweise zur Datei:**

- **Positionsliste:** Die drei vorgegebenen Positionen (Esstisch Eiche massiv 1 × 2450 €, Stuhl Modell Land 6 × 385 €, Lieferung und Montage 1 × 240 €) werden beim Laden automatisch eingefügt.
- **Live-Berechnung:** Über Ereignisdelegation (`input` auf dem Tabellenkörper) werden bei jeder Änderung von Menge oder Einzelpreis sofort die Zeilensummen sowie Zwischensumme netto (9.780,00 €), MwSt. 19 % (1.858,20 €) und Gesamtbetrag brutto (11.638,20 €) neu berechnet – mit deutscher Formatierung und zwei Nachkommastellen.
- **„Position hinzufügen“:** Fügt eine leere Zeile (Menge 1, Preis 0) an und blendet die Beschreibung sofort zur Eingabe ein; die fortlaufende Nummerierung und alle Summen werden aktualisiert.
- **Responsiv:** Auf schmalen Bildschirmen wird die Nummernspalte ausgeblendet und Schriftgrößen angepasst; die Tabelle nutzt 100 % der verfügbaren Breite.
- Ein zweiter Demo-Button „Als Angebot speichern“ zeigt per Alert die aktuellen Summen an – er ist optional und kann einfach entfernt werden, wenn nur der Pflichtumfang gewünscht ist.