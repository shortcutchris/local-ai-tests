```html
<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Angebotskalkulator – Werkstatt Eiche &amp; Sohn</title>
<style>
  :root {
    --holz: #8b5a2b;
    --holz-dunkel: #5c3a1a;
    --hintergrund: #f5f1ea;
    --zeile-gerade: #fffdf9;
    --zeile-ungerade: #f0e9dd;
    --rand: #d8cbb8;
  }

  * { box-sizing: border-box; }

  body {
    margin: 0;
    font-family: Georgia, "Times New Roman", serif;
    background: var(--hintergrund);
    color: #2b241b;
    line-height: 1.5;
  }

  .behaelter {
    max-width: 860px;
    margin: 0 auto;
    padding: 24px 16px 48px;
  }

  header {
    text-align: center;
    margin-bottom: 28px;
  }

  header h1 {
    margin: 0 0 6px;
    color: var(--holz-dunkel);
    font-size: 1.9rem;
  }

  header p {
    margin: 0;
    color: #6b5d4a;
    font-style: italic;
  }

  .tabelle-feld {
    overflow-x: auto;
    background: var(--zeile-gerade);
    border: 1px solid var(--rand);
    border-radius: 8px;
  }

  table {
    width: 100%;
    border-collapse: collapse;
    min-width: 520px;
  }

  thead th {
    background: var(--holz);
    color: #fff;
    padding: 10px 12px;
    text-align: left;
    font-size: 0.95rem;
    white-space: nowrap;
  }

  tbody td {
    padding: 8px 12px;
    border-top: 1px solid var(--rand);
    vertical-align: middle;
  }

  tbody tr:nth-child(even) { background: var(--zeile-ungerade); }
  tbody tr:nth-child(odd)  { background: var(--zeile-gerade); }

  .zahl-spalte { text-align: right; }

  input.feld {
    width: 100%;
    padding: 7px 8px;
    font-family: inherit;
    font-size: 0.95rem;
    border: 1px solid var(--rand);
    border-radius: 4px;
    background: #fff;
  }

  input.feld:focus {
    outline: 2px solid var(--holz);
    outline-offset: 1px;
  }

  input.menge { width: 90px; }
  input.preis { width: 130px; text-align: right; }

  .gesamt-zelle {
    text-align: right;
    font-weight: bold;
    white-space: nowrap;
  }

  .loeschen {
    background: none;
    border: none;
    color: #a33;
    cursor: pointer;
    font-size: 1.1rem;
    padding: 4px 8px;
    border-radius: 4px;
  }
  .loeschen:hover { background: #f3dcd8; }

  .summen {
    margin-top: 20px;
    display: flex;
    justify-content: flex-end;
  }

  .summen-inhalt {
    width: 300px;
    max-width: 100%;
    background: var(--zeile-gerade);
    border: 1px solid var(--rand);
    border-radius: 8px;
    padding: 12px 18px;
  }

  .summen-inhalt .zeile {
    display: flex;
    justify-content: space-between;
    padding: 5px 0;
  }

  .summen-inhalt .gesamt {
    border-top: 2px solid var(--holz);
    margin-top: 6px;
    padding-top: 10px;
    font-weight: bold;
    font-size: 1.1rem;
    color: var(--holz-dunkel);
  }

  .knopf {
    margin-top: 20px;
    background: var(--holz);
    color: #fff;
    border: none;
    padding: 11px 22px;
    font-family: inherit;
    font-size: 1rem;
    border-radius: 6px;
    cursor: pointer;
    transition: background 0.15s;
  }

  .knopf:hover { background: var(--holz-dunkel); }

  @media (max-width: 480px) {
    header h1 { font-size: 1.5rem; }
    .summen { justify-content: stretch; }
    .summen-inhalt { width: 100%; }
  }
</style>
</head>
<body>

<div class="behaelter">
  <header>
    <h1>Werkstatt Eiche &amp; Sohn</h1>
    <p>Ihr Schreinerbetrieb – Angebotskalkulator</p>
  </header>

  <div class="tabelle-feld">
    <table id="positionstabelle">
      <thead>
        <tr>
          <th style="width:45%">Beschreibung</th>
          <th style="width:18%">Menge</th>
          <th style="width:22%" class="zahl-spalte">Einzelpreis (€)</th>
          <th class="zahl-spalte">Gesamt</th>
          <th style="width:35px"></th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><input class="feld beschreibung" type="text" value="Esstisch Eiche massiv"></td>
          <td><input class="feld menge" type="number" min="0" step="any" value="1"></td>
          <td><input class="feld preis" type="number" min="0" step="0.01" value="2450"></td>
          <td class="gesamt-zelle"></td>
          <td class="loeschen-zelle"></td>
        </tr>
        <tr>
          <td><input class="feld beschreibung" type="text" value="Stuhl Modell Land"></td>
          <td><input class="feld menge" type="number" min="0" step="any" value="6"></td>
          <td><input class="feld preis" type="number" min="0" step="0.01" value="385"></td>
          <td class="gesamt-zelle"></td>
          <td class="loeschen-zelle"></td>
        </tr>
        <tr>
          <td><input class="feld beschreibung" type="text" value="Lieferung und Montage"></td>
          <td><input class="feld menge" type="number" min="0" step="any" value="1" title="Pauschale"></td>
          <td><input class="feld preis" type="number" min="0" step="0.01" value="240"></td>
          <td class="gesamt-zelle"></td>
          <td class="loeschen-zelle"></td>
        </tr>
      </tbody>
    </table>
  </div>

  <div class="summen">
    <div class="summen-inhalt">
      <div class="zeile"><span>Zwischensumme netto:</span><span id="zwischensumme">0,00 €</span></div>
      <div class="zeile"><span>Mehrwertsteuer (19 %):</span><span id="mwst">0,00 €</span></div>
      <div class="zeile gesamt"><span>Gesamtbetrag brutto:</span><span id="gesamtbrutto">0,00 €</span></div>
    </div>
  </div>

  <button class="knopf" id="hinbuegen">Position hinzufügen</button>
</div>

<script>
(function () {
  "use strict";

  var tabelle = document.getElementById("positionstabelle");
  var tbody = tabelle.querySelector("tbody");
  var fmt = new Intl.NumberFormat("de-DE", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2
  });

  function formatEuro(wert) {
    return fmt.format(wert) + " €";
  }

  function zeilenGesamt(zeile) {
    var menge = parseFloat(zeile.querySelector(".menge").value) || 0;
    var preis = parseFloat(zeile.querySelector(".preis").value) || 0;
    return menge * preis;
  }

  function neuBerechnen() {
    var netto = 0;
    var zeilen = tbody.querySelectorAll("tr");
    for (var i = 0; i < zeilen.length; i++) {
      var g = zeilenGesamt(zeilen[i]);
      netto += g;
      zeilen[i].querySelector(".gesamt-zelle").textContent = formatEuro(g);
    }
    var mwst = netto * 0.19;
    document.getElementById("zwischensumme").textContent = formatEuro(netto);
    document.getElementById("mwst").textContent = formatEuro(mwst);
    document.getElementById("gesamtbrutto").textContent = formatEuro(netto + mwst);
  }

  function zeileHinzufuegen() {
    var tr = document.createElement("tr");

    var tdBeschreibung = document.createElement("td");
    var inputB = document.createElement("input");
    inputB.className = "feld beschreibung";
    inputB.type = "text";
    inputB.placeholder = "Beschreibung";
    tdBeschreibung.appendChild(inputB);

    var tdMenge = document.createElement("td");
    var inputM = document.createElement("input");
    inputM.className = "feld menge";
    inputM.type = "number";
    inputM.min = "0";
    inputM.step = "any";
    inputM.value = "1";
    tdMenge.appendChild(inputM);

    var tdPreis = document.createElement("td");
    var inputP = document.createElement("input");
    inputP.className = "feld preis";
    inputP.type = "number";
    inputP.min = "0";
    inputP.step = "0.01";
    inputP.value = "0";
    inputP.placeholder = "0,00";
    tdPreis.appendChild(inputP);

    var tdGesamt = document.createElement("td");
    tdGesamt.className = "gesamt-zelle";

    var tdLoeschen = document.createElement("td");
    tdLoeschen.className = "loeschen-zelle";
    var btn = document.createElement("button");
    btn.className = "loeschen";
    btn.type = "button";
    btn.textContent = "✕";
    btn.title = "Position löschen";
    btn.addEventListener("click", function () {
      tr.remove();
      neuBerechnen();
    });
    tdLoeschen.appendChild(btn);

    tr.appendChild(tdBeschreibung);
    tr.appendChild(tdMenge);
    tr.appendChild(tdPreis);
    tr.appendChild(tdGesamt);
    tr.appendChild(tdLoeschen);
    tbody.appendChild(tr);

    neuBerechnen();
  }

  // Sofortige Neuberechnung bei jeder Änderung
  tbody.addEventListener("input", neuBerechnen);

  document.getElementById("hinbuegen").addEventListener("click", zeileHinzufuegen);

  // Initiale Berechnung beim Laden
  neuBerechnen();
})();
</script>

</body>
</html>
```