"""Simulated DO-threshold aeration (ON below 5 mg/L, OFF above 7 mg/L) vs continuous aeration.
Run-time comparison only: no pump power is assumed. DO values are generated (synthetic)."""
import json, sys
import pandas as pd

csv = sys.argv[1] if len(sys.argv) > 1 else '../data/processed/my_data.csv'
STEP_MIN, LOW, HIGH = 15, 5.0, 7.0
do = pd.read_csv(csv)['DO'].to_numpy()          # chronological, 15-minute readings
state, on = 0, 0
for v in do:
    if v < LOW:
        state = 1
    elif v > HIGH:
        state = 0
    on += state
smart_h = on * STEP_MIN / 60
cont_h = len(do) * STEP_MIN / 60
res = {'records': len(do), 'step_minutes': STEP_MIN, 'smart_hours': round(smart_h, 2),
       'continuous_hours': round(cont_h, 2), 'runtime_saving_percent': round((1 - smart_h / cont_h) * 100, 2)}
print(json.dumps(res, indent=2))
json.dump(res, open('../results/aeration_simulation.json', 'w'), indent=2)
