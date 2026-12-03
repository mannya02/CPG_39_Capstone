"""Test the prototype's estimation assumptions on the research data:
COD = 52.5 + 1.81*TSS  and  BOD = 0.25*COD."""
import json, sys
import numpy as np
import pandas as pd
from scipy import stats

csv = sys.argv[1] if len(sys.argv) > 1 else '../data/processed/my_data.csv'
d = pd.read_csv(csv)[['BOD', 'COD', 'TSS']]
out = {'n': len(d), 'means': d.mean().round(2).to_dict()}

def fit(df):
    r = stats.linregress(df['TSS'], df['COD'])
    return {'intercept': round(r.intercept, 2), 'slope': round(r.slope, 3),
            'R2': round(r.rvalue ** 2, 4), 'n': len(df)}

out['cod_vs_tss_all'] = fit(d)
out['pearson_tss_cod'] = round(d['TSS'].corr(d['COD']), 3)
out['cod_vs_tss_top1pct_tss_removed'] = fit(d[d['TSS'] <= d['TSS'].quantile(0.99)])
ratio = d['BOD'] / d['COD']
out['bod_cod_ratio'] = {'median': round(ratio.median(), 3),
                        'q1': round(ratio.quantile(.25), 3), 'q3': round(ratio.quantile(.75), 3)}
top = ratio.round(3).value_counts().head(5)
out['top5_ratio_values'] = {str(k): int(v) for k, v in top.items()}
out['top5_share_percent'] = round(top.sum() / len(d) * 100, 1)
out['pearson_bod_cod'] = round(d['BOD'].corr(d['COD']), 3)
out['max_repeat_tss_value'] = int(d['TSS'].round(2).value_counts().max())
print(json.dumps(out, indent=2))
json.dump(out, open('../results/prototype_assumption_check.json', 'w'), indent=2)
