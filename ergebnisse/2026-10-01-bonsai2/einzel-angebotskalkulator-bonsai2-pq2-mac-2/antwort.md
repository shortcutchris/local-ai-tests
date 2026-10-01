```html
<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Angebotskalkulator – Werkstatt Eiche &amp; Sohn</title>
<style>
    :root {
        --holz-dunkel: #3e2b1e;
        --holz-mittel: #7a5230;
        --holz-hell: #f6efe6;
        --akzent: #b5651d;
        --text: #2b241c;
        --runds: 10px;
    }

    * {
        margin: 0;
        padding: 0;
        box-sizing: border-box;
    }

    body {
        font-family: "Segoe UI", Verdana, Arial, sans-serif;
        background: linear-gradient(180deg, #efe6d8 0%, #e5d7c0 100%);
        color: var(--text);
        line-height: 1.5;
        min-height: 100vh;
        padding: 20px 12px 40px;
    }

    .wrapper {
        max-width: 860px;
        margin: 0 auto;
    }

    header {
        background: var(--holz-dunkel);
        color: #f4ead8;
        border-radius: var(--runds);
        padding: 24px 28px;
        text-align: center;
        box-shadow: 0 4px 12px rgba(62, 43, 30, 0.25);
        margin-bottom: 24px;
    }

    header h1 {
        font-size: clamp(1.4rem, 4vw, 2rem);
        letter-spacing: 0.5px;
        margin-bottom: 6px;
    }

    header p {
        color: #d8c6ab;
        font-size: clamp(0.85rem, 2.5vw, 1rem);
        font-style: italic;
    }

    .kalkulator {
        background: var(--holz-hell);
        border: 2px solid var(--holz-mittel);
        border-radius: var(--runds);
        padding: 20px;
        box-shadow: 0 4px 12px rgba(122, 82, 48, 0.15);
    }

    .tabelle-wrap {
        overflow-x: auto;
        border-radius: 6px;
    }

    table {
        width: 100%;
        border-collapse: collapse;
        min-width: 480px;
        font-size: 0.95rem;
    }

    thead th {
        background: var(--holz-mittel);
        color: #fff;
        text-align: left;
        padding: 10px 12px;
        border-radius: 4px 4px 0 0;
    }

    thead th:last-child {
        border-radius: 4px 4px 0 0;
    }

    thead th:nth-last-child(3),
    thead th:nth-last-child(2),
    thead th:last-child {
        text-align: right;
    }

    tbody tr td {
        padding: 8px 12px;
        border-bottom: 1px dashed #c9b48f;
    }

    tbody tr:nth-child(even) {
        background: #f0e6d4;
    }

    tbody tr:last-child td {
        border-bottom: none;
    }

    input {
        font-family: inherit;
        font-size: inherit;
        width: 100%;
        padding: 7px 10px;
        border: 1px solid #b99a6a;
        border-radius: 6px;
        background: #fff;
        color: var(--text);
        transition: border-color 0.15s, box-shadow 0.15s;
    }

    input:focus {
        outline: none;
        border-color: var(--akzent);
        box-shadow: 0 0 0 3px rgba(181, 101, 29, 0.2);
    }

    input::-webkit-outer-spin-button,
    input::-webkit-inner-spin-button {
        -webkit-appearance: none;
        margin: 0;
    }

    .menge, .einpreis, .gesamt {
        max-width: 130px;
        text-align: right;
    }

    .beschreibung {
        min-width: 200px;
    }

    .gesamt {
        font-weight: 700;
        color: var(--holz-dunkel);
        background: #fff;
        border: 1px solid #d6c6a3;
        border-radius: 6px;
        padding: 7px 10px;
    }

    .zeile-aktionen {
        display: none;
    }

    .btn-add {
        display: block;
        width: 100%;
        margin-top: 16px;
        padding: 12px;
        font-size: 1rem;
        font-weight: 600;
        color: #fff;
        background: var(--akzent);
        border: none;
        border-radius: var(--runds);
        cursor: pointer;
        letter-spacing: 0.3px;
        transition: background 0.15s, transform 0.1s;
    }

    .btn-add:hover {
        background: #9a5413;
        transform: translateY(-1px);
    }

    .btn-add:active {
        transform: translateY(0);
    }

    .summensection {
        background: #fff;
        border: 2px solid var(--holz-mittel);
        border-radius: var(--runds);
        padding: 18px 24px;
        margin-top: 20px;
        box-shadow: 0 4px 12px rgba(122, 82, 48, 0.1);
        font-size: 1rem;
    }

    .zeile {
        display: flex;
        justify-content: space-between;
        align-items: baseline;
        gap: 12px;
        padding: 6px 0;
        word-break: break-word;
    }

    .zeile strong {
        color: var(--holz-dunkel);
    }

    .summe-wert {
        font-weight: 700;
        font-variant-numeric: tabular-nums;
        white-space: nowrap;
        color: var(--holz-dunkel);
    }

    .zeile-brutto {
        border-top: 2px solid var(--holz-dunkel);
        margin-top: 6px;
        padding-top: 12px;
        font-size: 1.15rem;
    }

    .zeile-brutto .summe-wert {
        font-size: 1.15rem;
    }

    .zeile-steuereinsatz {
        font-size: 0.92em;
        color: #6b5a45;
    }

    footer {
        text-align: center;
        margin-top: 24px;
        font-size: 0.8rem;
        color: #7d6a52;
    }

    @media (max-width: 520px) {
        .kalkulator {
            padding: 14px;
        }
        .summensection {
            padding: 14px 14px;
        }
        .beschreibung {
            min-width: 0;
        }
    }
</style>
</head>
<body>

<div class="wrapper">

    <header>
        <h1>Werkstatt Eiche &amp; Sohn</h1>
        <p>Maßschreinerei · Möbel · Maßarbeit</p>
    </header>

    <section class="kalkulator">
        <div class="tabelle-wrap">
            <table id="positionen">
                <thead>
                    <tr>
                        <th>Beschreibung</th>
                        <th>Menge</th>
                        <th>Einzelpreis &euro;</th>
                        <th>Gesamt &euro;</th>
                    </tr>
                </thead>
                <tbody id="positionenBody">
                    <tr>
                        <td class="beschreibung"><input type="text" value="Esstisch Eiche massiv"></td>
                        <td class="menge"><input type="number" step="1" min="0" value="1" class="menge-input"></td>
                        <td class="einpreis"><input type="number" step="0.01" min="0" value="2450" class="einpreis-input"></td>
                        <td class="gesamt"><span class="gesamt-wert"></span></td>
                    </tr>
                    <tr>
                        <td class="beschreibung"><input type="text" value="Stuhl Modell Land"></td>
                        <td class="menge"><input type="number" step="1" min="0" value="6" class="menge-input"></td>
                        <td class="einpreis"><input type="number" step="0.01" min="0" value="385" class="einpreis-input"></td>
                        <td class="gesamt"><span class="gesamt-wert"></span></td>
                    </tr>
                    <tr>
                        <td class="beschreibung"><input type="text" value="Lieferung und Montage"></td>
                        <td class="menge"><input type="number" step="1" min="0" value="1" class="menge-input"></td>
                        <td class="einpreis"><input type="number" step="0.01" min="0" value="240" class="einpreis-input"></td>
                        <td class="gesamt"><span class="gesamt-wert"></span></td>
                    </tr>
                </tbody>
            </table>
        </div>

        <button type="button" id="btnAdd">+ Position hinzufügen</button>
    </section>

    <section class="summensection" aria-label="Gesamtsumme">
        <div class="zeile">
            <strong>Zwischensumme netto</strong>
            <span class="summe-wert" id="netto"></span>
        </div>
        <div class="zeile zeile-steuereinsatz">
            <span class="summe-wert" style="font-weight: 500;">Mehrwertsteuer 19&nbsp;%</span>
            <span class="summe-wert" id="steuer"></span>
        </div>
        <div class="zeile zeile-brutto">
            <strong>Gesamtbetrag brutto</strong>
            <span class="summe-wert" id="brutto"></span>
        </div>
    </section>

    <footer>
        Alle Preise in Euro inkl. MwSt. · Angebot gültig bis auf Weiteres
    </footer>
</div>

<script>
(function () {
    "use strict";

    var STEUER_SATZ = 0.19;
    var format = new Intl.NumberFormat("de-DE", {
        style: "currency",
        currency: "EUR",
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
    });

    var tabelle = document.getElementById("positionen");
    var body = tabelle.tBodies[0];
    var btnAdd = document.getElementById("btnAdd");

    function wertEinlesen(element) {
        var w = parseFloat(element.value);
        return isNaN(w) || w < 0 ? 0 : w;
    }

    function rowUpdate(row) {
        var menge = wertEinlesen(row.querySelector(".menge-input"));
        var einpreis = wertEinlesen(row.querySelector(".einpreis-input"));
        row.querySelector(".gesamt-wert").textContent = format.format(menge * einpreis);
        return menge * einpreis;
    }

    function summenBerechnen() {
        var netto = 0;
        Array.prototype.forEach.call(body.rows, function (row) {
            netto += rowUpdate(row);
        });
        var steuer = netto * STEUER_SATZ;
        var brutto = netto + steuer;

        document.getElementById("netto").textContent = format.format(netto);
        document.getElementById("steuer").textContent = format.format(steuer);
        document.getElementById("brutto").textContent = format.format(brutto);
    }

    function rowBinden(row) {
        row.querySelector(".menge-input").addEventListener("input", summenBerechnen);
        row.querySelector(".einpreis-input").addEventListener("input", summenBerechnen);
    }

    function zeileHinzufuegen() {
        var row = document.createElement("tr");
        row.innerHTML =
            '<td class="beschreibung"><input type="text" placeholder="Beschreibung..."></td>' +
            '<td class="menge"><input type="number" step="1" min="0" value="1" class="menge-input" placeholder="0"></td>' +
            '<td class="einpreis"><input type="number" step="0.01" min="0" value="0" class="einpreis-input" placeholder="0,00"></td>' +
            '<td class="gesamt"><span class="gesamt-wert">0,00&nbsp;&euro;</span></td>';
        body.appendChild(row);
        rowBinden(row);
        summenBerechnen();
        row.querySelector(".menge-input").focus();
    }

    btnAdd.addEventListener("click", zeileHinzufuegen);

    // Alle Eingabefelder im Tabellenkörper verdrahten
    Array.prototype.forEach.call(tabelle.querySelectorAll(
        ".menge-input, .einpreis-input"
    ), function (input) {
        input.addEventListener("input", summenBerechnen);
    });

    summenBerechnen();
})();
</script>

</body>
</html>
```