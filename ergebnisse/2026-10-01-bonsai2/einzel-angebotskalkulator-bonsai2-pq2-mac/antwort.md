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
    font-family: "Segoe UI", Arial, sans-serif;
    background: #f4f1ea;
    color: #333;
    display: flex;
    justify-content: center;
    padding: 2rem 1rem;
  }

  .container {
    width: 100%;
    max-width: 860px;
    background: #fff;
    border-radius: 10px;
    box-shadow: 0 4px 18px rgba(0, 0, 0, 0.12);
    overflow: hidden;
  }

  header {
    background: #5a4232;
    color: #f7f1e6;
    padding: 1.4rem 1.8rem;
  }

  header h1 {
    margin: 0;
    font-size: 1.6rem;
  }

  header p {
    margin: 0.3rem 0 0;
    font-size: 0.95rem;
    opacity: 0.9;
  }

  .toolbar {
    display: flex;
    flex-wrap: wrap;
    gap: 0.8rem;
    padding: 1rem 1.8rem;
    border-bottom: 1px solid #e5e0d5;
  }

  button {
    background: #5a4232;
    color: #f7f1e6;
    border: none;
    padding: 0.6rem 1.2rem;
    font-size: 1rem;
    border-radius: 6px;
    cursor: pointer;
    transition: background 0.2s ease;
  }

  button:hover {
    background: #6f5240;
  }

  table {
    width: 100%;
    border-collapse: collapse;
  }

  thead {
    background: #e8e1d3;
  }

  th {
    text-align: left;
    padding: 0.8rem 1rem;
    font-weight: 600;
    border-bottom: 2px solid #d6cfbf;
  }

  .num-col {
    text-align: right;
  }

  td {
    padding: 0.7rem 1rem;
    border-bottom: 1px solid #e5e0d5;
    vertical-align: middle;
  }

  td input {
    width: 100%;
    max-width: 150px;
    padding: 0.45rem 0.6rem;
    border: 1px solid #ccc;
    border-radius: 5px;
    font-size: 1rem;
    font-family: inherit;
  }

  td input:focus {
    outline: none;
    border-color: #5a4232;
    box-shadow: 0 0 0 2px rgba(90, 66, 50, 0.15);
  }

  td input.quantity {
    width: 80px;
    text-align: center;
    font-weight: 600;
  }

  td input.price {
    text-align: right;
  }

  td.total {
    text-align: right;
    font-weight: 600;
    white-space: nowrap;
  }

  tr:nth-child(even) {
    background: #faf8f3;
  }

  .empty-desc {
    color: #8a8378;
  }

  .summary {
    padding: 1.4rem 1.8rem 1.8rem;
  }

  .summary-row {
    display: flex;
    justify-content: space-between;
    gap: 1rem;
    padding: 0.55rem 0.9rem;
    font-size: 1.05rem;
  }

  .summary-row.total-row {
    border-top: 2px solid #5a4232;
    margin-top: 0.6rem;
    padding-top: 0.9rem;
    font-size: 1.25rem;
    font-weight: 700;
    background: #f6f2ea;
    border-radius: 6px;
  }

  .summary-label {
    font-weight: 600;
  }

  .summary-value {
    font-variant-numeric: tabular-nums;
    white-space: nowrap;
  }

  @media (max-width: 600px) {
    header, .toolbar, .summary {
      padding: 1rem;
    }

    th, td {
      padding: 0.7rem 0.6rem;
      font-size: 0.9rem;
    }

    td input {
      font-size: 0.95rem;
      max-width: none;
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

    <div class="toolbar">
      <button id="add-row" type="button">Position hinzufügen</button>
    </div>

    <table>
      <thead>
        <tr>
          <th>Beschreibung</th>
          <th class="num-col">Menge</th>
          <th class="num-col">Einzelpreis (€)</th>
          <th class="num-col">Gesamt (€)</th>
        </tr>
      </thead>
      <tbody id="row-body">
      </tbody>
    </table>

    <div class="summary">
      <div class="summary-row">
        <span class="summary-label">Zwischensumme netto</span>
        <span class="summary-value" id="subtotal">0,00 €</span>
      </div>
      <div class="summary-row">
        <span class="summary-label">Mehrwertsteuer (19&nbsp;%)</span>
        <span class="summary-value" id="vat">0,00 €</span>
      </div>
      <div class="summary-row total-row">
        <span class="summary-label">Gesamtbetrag brutto</span>
        <span class="summary-value" id="grand-total">0,00 €</span>
      </div>
    </div>
  </div>

  <script>
    (function () {
      var VAT_RATE = 0.19;
      var body = document.getElementById('row-body');

      // Vorbehaftete Positionen
      var initialRows = [
        { desc: 'Esstisch Eiche massiv', qty: 1,   price: 2450 },
        { desc: 'Stuhl Modell Land',     qty: 6,   price: 385  },
        { desc: 'Lieferung und Montage', qty: 1,   price: 240  }
      ];

      function formatEuro(value) {
        return value.toLocaleString('de-DE', {
          style: 'currency',
          currency: 'EUR',
          minimumFractionDigits: 2,
          maximumFractionDigits: 2
        });
      }

      function parseNumber(rawValue) {
        var num = parseFloat(rawValue.replace(',', '.'));
        return isNaN(num) || num < 0 ? 0 : num;
      }

      function buildRow(desc, qty, price) {
        var tr = document.createElement('tr');

        var tdDesc = document.createElement('td');
        var inputDesc = document.createElement('input');
        inputDesc.type = 'text';
        inputDesc.value = desc;
        if (!desc) {
          inputDesc.placeholder = 'Position beschreiben …';
          tdDesc.classList.add('empty-desc');
        }
        tdDesc.appendChild(inputDesc);

        var tdQty = document.createElement('td');
        tdQty.className = 'num-col';
        var inputQty = document.createElement('input');
        inputQty.type = 'text';
        inputQty.inputMode = 'decimal';
        inputQty.value = qty;
        tdQty.appendChild(inputQty);

        var tdPrice = document.createElement('td');
        tdPrice.className = 'num-col';
        var inputPrice = document.createElement('input');
        inputPrice.type = 'text';
        inputPrice.inputMode = 'decimal';
        inputPrice.value = price;
        tdPrice.appendChild(inputPrice);

        var tdTotal = document.createElement('td');
        tdTotal.className = 'num-col total';
        tdTotal.textContent = formatEuro(qty * price);

        tr.append(tdDesc, tdQty, tdPrice, tdTotal);
        return tr;
      }

      // Row einbauen und Summen aktualisieren
      function addRow(desc, qty, price) {
        var tr = buildRow(desc, qty, price);
        tr.querySelector('[type=text]').addEventListener('input', recalculate);
        tr.querySelector('input[placeholder]').addEventListener('input', recalculate);
        tr.querySelectorAll('input').forEach(function (el) {
          el.addEventListener('input', recalculate);
        });
        body.appendChild(tr);
        recalculate();
      }

      // Alle Zeilen neu berechnen und die Summen anzeigen
      function recalculate() {
        var subTotal = 0;
        Array.prototype.forEach.call(body.querySelectorAll('tr'), function (tr) {
          var inputs = tr.querySelectorAll('input');
          var qty = parseNumber(inputs[0].value);
          var price = parseNumber(inputs[1].value);
          var lineTotal = qty * price;
          subTotal += lineTotal;
          tr.querySelector('td.total').textContent = formatEuro(lineTotal);
        });

        var vat = subTotal * VAT_RATE;
        var grandTotal = subTotal + vat;

        document.getElementById('subtotal').textContent = formatEuro(subTotal);
        document.getElementById('vat').textContent = formatEuro(vat);
        document.getElementById('grand-total').textContent = formatEuro(grandTotal);
      }

      // Vorbehaftete Positionen einfügen
      initialRows.forEach(function (row) {
        addRow(row.desc, row.qty, row.price);
      });

      document.getElementById('add-row').addEventListener('click', function () {
        addRow('', '', '');
      });
    })();
  </script>
</body>
</html>
```