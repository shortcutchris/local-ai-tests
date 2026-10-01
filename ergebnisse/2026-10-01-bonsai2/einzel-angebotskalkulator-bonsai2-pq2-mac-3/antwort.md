```html
<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Angebotskalkulator – Werkstatt Eiche &amp; Sohn</title>
<style>
    * {
        margin: 0;
        padding: 0;
        box-sizing: border-box;
    }

    body {
        font-family: Georgia, "Times New Roman", serif;
        background: #f4f1eb;
        color: #2c2419;
        line-height: 1.5;
        min-height: 100vh;
        display: flex;
        flex-direction: column;
        align-items: center;
        padding: 1.5rem 0 3rem;
    }

    .container {
        width: 100%;
        max-width: 820px;
    }

    header {
        text-align: center;
        margin-bottom: 1.75rem;
    }

    header .firma {
        font-size: clamp(1.5rem, 4vw, 2.25rem);
        font-weight: bold;
        letter-spacing: 0.02em;
        color: #4a3620;
    }

    header .untertitel {
        margin-top: 0.35rem;
        font-size: clamp(0.95rem, 2.5vw, 1.15rem);
        color: #7a6a55;
        font-style: italic;
    }

    header .linie {
        width: min(60%, 320px);
        height: 2px;
        background: #c9b99c;
        margin: 0.9rem auto 0;
    }

    .tabelle-wrapper {
        background: #ffffff;
        border: 1px solid #d8cbb8;
        border-radius: 8px;
        box-shadow: 0 3px 10px rgba(90, 70, 45, 0.12);
        overflow: hidden;
    }

    .tabelle {
        width: 100%;
        min-width: 520px;
        border-collapse: collapse;
        table-layout: fixed;
    }

    .tabelle thead {
        background: #e9e2d3;
    }

    .tabelle thead th {
        padding: 0.8rem 0.75rem;
        text-align: left;
        font-size: 0.85rem;
        font-weight: bold;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #4a3620;
        border-bottom: 2px solid #c9b99c;
    }

    .tabelle tbody td {
        padding: 0.7rem;
        border-bottom: 1px solid #e5dccb;
        vertical-align: middle;
        overflow-wrap: anywhere;
    }

    .tabelle thead th:nth-child(1),
    .tabelle tbody td:nth-child(1) {
        width: 50%;
    }

    .tabelle thead th:nth-child(2),
    .tabelle tbody td:nth-child(2) {
        width: 12%;
        text-align: right;
    }

    .tabelle thead th:nth-child(3),
    .tabelle tbody td:nth-child(3) {
        width: 18%;
        text-align: right;
    }

    .tabelle thead th:nth-child(4),
    .tabelle tbody td:nth-child(4) {
        width: 18%;
        text-align: right;
    }

    .einzelnennung {
        width: 100%;
        font: inherit;
        background: #fffdf8;
        color: #2c2419;
        border: 1px solid #d8cbb8;
        border-radius: 5px;
        padding: 0.45rem 0.6rem;
        transition: border-color 0.15s, box-shadow 0.15s;
    }

    .einzelnennung:focus {
        outline: none;
        border-color: #8a7457;
        box-shadow: 0 0 0 3px rgba(138, 116, 87, 0.15);
    }

    .zahlfeld {
        width: 100%;
        font: inherit;
        text-align: right;
        background: #fffdf8;
        color: #2c2419;
        border: 1px solid #d8cbb8;
        border-radius: 5px;
        padding: 0.45rem 0.5rem;
        transition: border-color 0.15s, box-shadow 0.15s;
        -moz-appearance: textfield;
        appearance: textfield;
        /* versteckte Wheel/Spin-Arrows */
        scrollbar-width: none;
    }

    .zahlfeld:focus {
        outline: none;
        border-color: #8a7457;
        box-shadow: 0 0 0 3px rgba(138, 116, 87, 0.15);
    }

    .zahlfeld::-webkit-inner-spin-button,
    .zahlfeld::-webkit-outer-spin-button {
        -webkit-appearance: none;
        margin: 0;
    }

    .gehalt {
        font-variant-numeric: tabular-nums;
        font-weight: 700;
        color: #3f3427;
    }

    .summengruppe {
        margin-top: 1rem;
        background: #f8f5ef;
        border: 1px solid #d8cbb8;
        border-radius: 8px;
        padding: 1.25rem 1.5rem;
        display: flex;
        flex-direction: column;
        gap: 0.55rem;
        min-height: 150px;
    }

    .summengruppe h3 {
        font-size: 0.9rem;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: #7a6a55;
        margin-bottom: 0.15rem;
    }

    .summenzeile {
        display: flex;
        justify-content: space-between;
        align-items: baseline;
        font-size: clamp(1rem, 2.5vw, 1.2rem);
    }

    .summenzeile span.label {
        color: #4a3620;
    }

    .summenzeile span.wert {
        font-variant-numeric: tabular-nums;
        font-weight: 700;
        min-width: 12rem;
        text-align: right;
    }

    .summe-gross {
        border-top: 2px double #c9b99c;
        margin-top: 0.45rem;
        padding-top: 0.55rem;
        font-size: clamp(1.15rem, 3vw, 1.45rem);
        color: #4a3620;
    }

    .summe-gross span.label {
        font-weight: bold;
    }

    .aktionen {
        margin-top: 1rem;
        display: flex;
        justify-content: flex-end;
        gap: 0.75rem;
    }

    button.hinzufuegen {
        font: inherit;
        font-size: 0.95rem;
        background: #5f4b32;
        color: #f7f2e8;
        border: 1px solid #5f4b32;
        border-radius: 6px;
        padding: 0.6rem 1.2rem;
        cursor: pointer;
        transition: background 0.15s, transform 0.08s;
    }

    button.hinzufuegen:hover {
        background: #6f5940;
    }

    button.hinzufuegen:active {
        transform: scale(0.97);
    }

    footer {
        margin-top: 2rem;
        font-size: 0.8rem;
        color: #9a8a73;
        text-align: center;
    }

    @media (max-width: 600px) {
        .aktionen {
            justify-content: center;
        }
        .summengruppe {
            padding: 1rem 0.9rem;
        }
    }
</style>
</head>
<body>

<div class="container">
    <header>
        <h1 class="firma">Werkstatt Eiche &amp; Sohn</h1>
        <p class="untertitel">Angebotskalkulator – Schreinerei</p>
        <div class="linie" aria-hidden="true"></div>
    </header>

    <section class="tabelle-wrapper" style="overflow-x: auto;">
        <table class="tabelle" id="positionen">
            <thead>
                <tr>
                    <th>Beschreibung</th>
                    <th>Menge</th>
                    <th>Einzelpreis (€)</th>
                    <th>Gesamt</th>
                </tr>
            </thead>
            <tbody id="positionen-tbody">
                <tr>
                    <td><input type="text" class="einzelnennung" value="Esstisch Eiche massiv"></td>
                    <td><input type="number" class="zahlfeld" id="menge-0" min="0" step="1" value="1"></td>
                    <td><input type="number" class="zahlfeld" id="preis-0" min="0" step="0.01" value="2450"></td>
                    <td class="gehalt" id="gesamt-0"></td>
                </tr>
                <tr>
                    <td><input type="text" class="einzelnennung" value="Stuhl Modell Land"></td>
                    <td><input type="number" class="zahlfeld" id="menge-1" min="0" step="1" value="6"></td>
                    <td><input type="number" class="zahlfeld" id="preis-1" min="0" step="0.01" value="385"></td>
                    <td class="gehalt" id="gesamt-1"></td>
                </tr>
                <tr>
                    <td><input type="text" class="einzelnennung" value="Lieferung und Montage"></td>
                    <td><input type="number" class="zahlfeld" id="menge-2" min="0" step="1" value="1"></td>
                    <td><input type="number" class="zahlfeld" id="preis-2" min="0" step="0.01" value="240"></td>
                    <td class="gehalt" id="gesamt-2"></td>
                </tr>
            </tbody>
        </table>
    </section>

    <section class="summengruppe">
        <h3>Summen</h3>
        <div class="summenzeile">
            <span class="label">Zwischensumme netto</span>
            <span class="wert" id="zwischensumme"></span>
        </div>
        <div class="summenzeile">
            <span class="label">Mehrwertsteuer 19&nbsp;%</span>
            <span class="wert" id="mst"></span>
        </div>
        <div class="summenzeile summe-gross">
            <span class="label">Gesamtbetrag brutto</span>
            <span class="wert" id="gesamtbrutto"></span>
        </div>
    </section>

    <div class="aktionen">
        <button type="button" class="hinzufuegen" id="hinzufuegen">Position hinzufügen</button>
    </div>

    <footer>Werkstatt Eiche &amp; Sohn · Alle Preise in Euro</footer>
</div>

<script>
    (function () {
        var STEUERSATZ_PROZENT = 19;
        var tbody = document.getElementById('positionen-tbody');
        var zwischensummeEl = document.getElementById('zwischensumme');
        var mstEl = document.getElementById('mst');
        var gesamtbruttoEl = document.getElementById('gesamtbrutto');
        var index = 0;

        function formatEuro(wert) {
            return wert.toLocaleString('de-DE', {
                style: 'currency',
                currency: 'EUR',
                minimumFractionDigits: 2,
                maximumFractionDigits: 2
            });
        }

        function wertLesen(feld) {
            var wert = parseFloat(feld.value);
            return isNaN(wert) || wert < 0 ? 0 : wert;
        }

        function berechnen() {
            var summeNetto = 0;

            for (var i = 0; i < tbody.rows.length; i++) {
                var zeile = tbody.rows[i];
                var menge = wertLesen(zeile.cells[1].querySelector('.zahlfeld'));
                var preis = wertLesen(zeile.cells[2].querySelector('.zahlfeld'));
                var gesamt = menge * preis;
                summeNetto += gesamt;

                zeile.cells[3].textContent = formatEuro(gesamt);
            }

            var mst = summeNetto * STEUERSATZ_PROZENT / 100;
            var brutto = summeNetto + mst;

            zwischensummeEl.textContent = formatEuro(summeNetto);
            mstEl.textContent = formatEuro(mst);
            gesamtbruttoEl.textContent = formatEuro(brutto);
        }

        function zeileHinzufuegen() {
            var tr = document.createElement('tr');
            var tds = [
                document.createElement('td'),
                document.createElement('td'),
                document.createElement('td'),
                document.createElement('td')
            ];

            tds[0].appendChild(
                document.createElement('input')
                    .type = 'text'
            );
            tds[0].lastChild.className = 'einzelnennung';
            tds[0].lastChild.placeholder = 'Beschreibung';

            tds[1].appendChild(
                document.createElement('input')
                    .type = 'number'
            );
            tds[1].lastChild.className = 'zahlfeld';
            tds[1].lastChild.min = '0';
            tds[1].lastChild.step = '1';

            tds[2].appendChild(
                document.createElement('input')
                    .type = 'number'
            );
            tds[2].lastChild.className = 'zahlfeld';
            tds[2].lastChild.min = '0';
            tds[2].lastChild.step = '0.01';

            tds[3].className = 'gehalt';

            for (var i = 0; i < 4; i++) {
                tr.appendChild(tds[i]);
            }
            tbody.appendChild(tr);
            berechnen();
        }

        tbody.addEventListener('input', berechnen);
        document.getElementById('hinzufuegen').addEventListener('click', zeileHinzufuegen);

        berechnen();
    })();
</script>

</body>
</html>
```