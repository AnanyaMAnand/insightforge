from pathlib import Path
import json
import numpy as np
import pandas as pd
from datetime import datetime

# create sample data
output = Path("data/sample_sales.xlsx")

months = pd.date_range(end=pd.Timestamp.today(), periods=24, freq='ME')
regions = ['North', 'South', 'West']
products = ['Electronics', 'Furniture', 'Office Supplies']
channels = ['Online', 'Retail']
salespeople = ['Alice', 'Bob', 'Carol', 'Dave']

rows = []
for m in months:
    for region in regions:
        for product in products:
            row = {}
            row['Date'] = m
            row['Region'] = region
            row['Product'] = product
            row['Category'] = 'General'
            row['Channel'] = np.random.choice(channels)
            row['Salesperson'] = np.random.choice(salespeople)
            base_qty = np.random.poisson(50)
            price = {
                'Electronics': 1200,
                'Furniture': 350,
                'Office Supplies': 25,
            }[product]
            revenue = base_qty * price * (1 + np.random.normal(0, 0.05))
            cost = revenue * (0.6 + np.random.normal(0, 0.02))
            profit = revenue - cost
            orders = max(1, int(base_qty // np.random.randint(1,4)))
            customers = max(1, int(orders * np.random.uniform(0.5, 1.2)))
            row['Quantity'] = int(base_qty)
            row['Orders'] = int(orders)
            row['Customers'] = int(customers)
            row['Revenue'] = round(float(revenue), 2)
            row['Cost'] = round(float(cost), 2)
            row['Profit'] = round(float(profit), 2)
            rows.append(row)

# Introduce subtle anomalies
# regional revenue collapse: South last month revenue decreased for electronics
if rows:
    last_month = months[-1]
    for r in rows:
        if r['Date'].to_period('M') == last_month.to_period('M') and r['Region']=='South' and r['Product']=='Electronics':
            r['Revenue'] = round(r['Revenue'] * 0.25, 2)
            r['Profit'] = round(r['Profit'] * 0.2, 2)

# product decline: Electronics 6 months ago lower
target_month = months[-6]
for r in rows:
    if r['Date'].to_period('M') == target_month.to_period('M') and r['Product']=='Electronics':
        r['Revenue'] = round(r['Revenue'] * 0.6, 2)

# profit spike: Furniture 3 months ago
target_month2 = months[-3]
for r in rows:
    if r['Date'].to_period('M') == target_month2.to_period('M') and r['Product']=='Furniture':
        r['Profit'] = round(r['Profit'] * 3.0, 2)

# create dataframe and save
df = pd.DataFrame(rows)

output.parent.mkdir(parents=True, exist_ok=True)
df.to_excel(output, index=False)
print(f"Wrote sample dataset to {output}")

# run orchestrator
try:
    from backend.app.agents.orchestrator import AnalysisOrchestrator
    orchestrator = AnalysisOrchestrator()
    result = orchestrator.run(Path(output))
    # convert to JSON-serializable
    def _safe(o):
        import numpy as _np
        import pandas as _pd
        if isinstance(o, (_np.integer, _np.floating)):
            return o.item()
        if isinstance(o, (_pd.Timestamp,)):
            return str(o)
        return o

    print(json.dumps(result.__dict__, default=_safe, indent=2))
except Exception as e:
    import traceback
    traceback.print_exc()
    print('Orchestration failed:', e)
