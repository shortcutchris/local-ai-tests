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
    margin: 0;
    padding: 0;
  }

  body {
    font-family: "Segoe UI", Arial, Helvetica, sans-serif;
    background: #f4f1ec;
    color: #2b2b2b;
    min-height: 100vh;
    display: flex;
    justify-content: center;
    padding: 20px 12px;
  }

  .container {
    background: #ffffff;
    border-radius: 10px;
    box-shadow: 0 4px 18px rgba(0, 0, 0, 0.10);
    width: 100%;
    max-width: 820px;
    padding: 28px 24px 32px;
  }

  header {
    text-align: center;
    margin-bottom: 24px;
    border-bottom: 2px solid #b8956a;
    padding-bottom: 16px;
  }

  header h1 {
    font-size: 1.6rem;
    color: #6b4f2a;
    letter-spacing: 0.5px;
  }

  header p {
    margin-top: 6px;
    color: #7a6a55;
    font-size: 0.95rem;
  }

  .table-wrap {
    width: 100%;
    overflow-x: auto;
  }

  table {
    width: 100%;
    border-collapse: collapse;
    font-size: 0.95rem;
  }

  thead th {
    background: #6b4f2a;
    color: #fff;
    text-align: left;
    padding: 10px 12px;
    font-weight: 600;
  }

  thead th.num,
  tbody td.num {
    text-align: right;
  }

  tbody td {
    padding: 8px 10px;
    border-bottom: 1px solid #e5ded4;
    vertical-align: middle;
  }

  input {
    width: 100%;
    padding: 8px 10px;
    border: 1px solid #cfc5b6;
    border-radius: 6px;
    font-size: 0.95rem;
    background: #fdfcf9;
  }

  input:focus {
    outline: none;
    border-color: #b8956a;
    box-shadow: 0 0 0 2px rgba(184, 149, 106, 0.25);
  }

  .col-desc   { width: 44%; }
  .col-menge  { width: 16%; }
  .col-einzel { width: 18%; }
  .col-gesamt { width: 22%; }

  input[type="number"] {
    text-align: right;
  }

  .total-cell {
    font-weight: 600;
    color: #4a3a22;
    text-align: right;
    white-space: nowrap;
  }

  .btn-row {
    margin-top: 16px;
  }

  button {
    background: #6b4f2a;
    color: #fff;
    border: none;
    border-radius: 6px;
    padding: 10px 18px;
    font-size: 0.95rem;
    cursor: pointer;
    transition: background 0.15s ease;
  }

  button:hover {
    background: #82623a;
  }

  .totals {
    margin-top: 22px;
    max-width: 380px;
    margin-left: auto;
    border-top: 2px solid #b8956a;
    padding-top: 14px;
  }

  .totals .row {
    display: flex;
    justify-content: space-between;
    padding: 6px 4px;
    font-size: 1rem;
  }

  .totals .row.grand {
    font-weight: 700;
    font-size: 1.15rem;
    color: #6b4f2a;
    border-top: 1px solid #e5ded4;
    margin-top: 6px;
    padding-top: 10px;
  }

  @media (max-width: 520px) {
    .container {
      padding: 20px 14px 24px;
    }

    header h1 {
      font-size: 1.25rem;
    }

    table,
    thead,
    tbody,
    tr,
    td {
      display: block;
      width: 100%;
    }

    thead {
      display: none;
    }

    tbody tr {
      border: 1px solid #e5ded4;
      border-radius: 8px;
      margin-bottom: 12px;
      padding: 8px 4px;
    }

    tbody td {
      display: flex;
      justify-content: space-between;
      align-items: center;
      border-bottom: none;
      padding: 6px 8px;
    }

    tbody td::before {
      content: attr(data-label);
      font-weight: 600;
      color: #7a6a55;
      font-size: 0.85rem;
    }

    td input {
      max-width: 62%;
    }

    td.total-cell::before {
      content: "Gesamt:";
    }
  }
</style>
</head>
<body>

<div class="container">
  <header>
    <h1>Werkstatt Eiche &amp; Sohn</h1>
    <p>Angebotskalkulator</p>
  </header>

  <div class="table-wrap">
    <table id="positions">
      <thead>
        <tr>
          <th class="col-desc">Beschreibung</th>
          <th class="col-menge num">Menge</th>
          <th class="col-einzel num">Einzelpreis (€)</th>
          <th class="col-gesamt num">Gesamt (€)</th>
        </tr>
      </thead>
      <tbody id="tbody">
        <tr>
          <td><input type="text" class="desc" value="Esstisch Eiche massiv"></td>
          <td class="num"><input type="number" class="menge" value="1" min="0" step="1"></td>
          <td class="num"><input type="number" class="einzel" value="2450" min="0" step="0.01"></td>
          <td class="total-cell" data-label=""></td>
        </tr>
        <tr>
          <td><input type="text" class="desc" value="Stuhl Modell Land"></td>
          <td class="num"><input type="number" class="menge" value="6" min="0" step="1"></td>
          <td class="num"><input type="number" class="einzel" value="385" min="0" step="0.01"></td>
          <td class="total-cell" data-label=""></td>
        </tr>
        <tr>
          <td><input type="text" class="desc" value="Lieferung und Montage"></td>
          <td class="num"><input type="number" class="menge" value="1" min="0" step="1"></td>
          <td class="num"><input type="number" class="einzel" value="240" min="0" step="0.01"></td>
          <td class="total-cell" data-label=""></td>
        </tr>
      </tbody>
    </table>
  </div>

  <div class="btn-row">
    <button type="button" id="addRow">Position hinzufügen</button>
  </div>

  <div class="totals">
    <div class="row">
      <span>Zwischensumme netto</span>
      <span id="netto">0,00 €</span>
    </div>
    <div class="row">
      <span>Mehrwertsteuer (19&nbsp;%)</span>
      <span id="mwst">0,00 €</span>
    </div>
    <div class="row grand">
      <span>Gesamtbetrag brutto</span>
      <span id="brutto">0,00 €</span>
    </div>
  </div>
</div>

<script>
  (function () {
    "use strict";

    var MWST = 0.19;
    var tbody = document.getElementById("tbody");
    var addBtn = document.getElementById("addRow");

    var fmtEUR = function (wert) {
      return wert.toLocaleString("de-DE", {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
      }) + " €";
    };

    var zeileGesamt = function (zeile) {
      var menge = parseFloat(zeile.querySelector(".menge").value) || 0;
      var einzel = parseFloat(zeile.querySelector(".einzel").value) || 0;
      return menge * einzel;
    };

    function aktualisieren() {
      var netto = 0;
      var zeilen = tbody.querySelectorAll("tr");

      for (var i = 0; i < zellenAnzahl(zeilen); i++) {
        var zeile = zeilen[i];
        var gesamt = zeileGesamt(zeile);
        netto += gesamt;
        var totalCell = zeile.querySelector(".total-cell");
        if (totalCell) {
          totalCell.textContent = fmtEUR(gesamt);
        }
      }

      var mwst = netto * MWST;
      var brutto = netto + mwst;

      document.getElementById("netto").textContent = fmtEUR(netto);
      document.getElementById("mwst").textContent = fmtEUR(mwst);
      document.getElementById("brutto").textContent = fmtEUR(brutto);
    }

    function zellenAnzahl(zeilen) {
      return zeilen.length;
    }

    function neueZeile() {
      var tr = document.createElement("tr");

      var tdDesc = document.createElement("td");
      tdDesc.setAttribute("data-label", "Beschreibung");
      var inputDesc = document.createElement("input");
      inputDesc.type = "text";
      inputDesc.className = "desc";
      inputDesc.value = "";
      inputDesc.placeholder = "Position";
      tdDesc.appendChild(inputDesc);

      var tdMenge = document.createElement("td");
      tdMenge.className = "num";
      tdMenge.setAttribute("data-label", "Menge");
      var inputMenge = document.createElement("input");
      inputMenge.type = "number";
      inputMenge.className = "menge";
      inputMenge.value = "1";
      inputMenge.min = "0";
      inputMenge.step = "1";
      tdMenge.appendChild(inputMenge);

      var tdEinzel = document.createElement("td");
      tdEinzel.className = "num";
      tdEinzel.setAttribute("data-label", "Einzelpreis (€)");
      var inputEinzel = document.createElement("input");
      inputEinzel.type = "number";
      inputEinzel.className = "einzel";
      inputEinzel.value = "0";
      inputEinzel.min = "0";
      inputEinzel.step = "0.01";
      tdEinzel.appendChild(inputEinzel);

      var tdTotal = document.createElement("td");
      tdTotal.className = "total-cell";
      tdTotal.setAttribute("data-label", "Gesamt");
      tdTotal.textContent = "0,00 €";

      tr.appendChild(tdDesc);
      tr.appendChild(tdMenge);
      tr.appendChild(tdEinzel);
      tr.appendChild(tdTotal);
      return tr;
    }

    addBtn.addEventListener("click", function () {
      tbody.appendChild(neueZeile());
      aktualisieren();
    });

    tbody.addEventListener("input", aktualisieren);

    // Initiale Berechnung beim Laden
    aktualisieren();
  })();
</script>

</body>
</html>
```