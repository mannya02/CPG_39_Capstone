"""Stacked ensemble (RF + Extra Trees + Gradient Boosting, Ridge meta-learner)."""
import json, sys
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import (RandomForestRegressor, ExtraTreesRegressor,
                              GradientBoostingRegressor, StackingRegressor)
from sklearn.linear_model import Ridge
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
from common import build_dataset, SEED

csv = sys.argv[1] if len(sys.argv) > 1 else '../data/processed/my_data.csv'
X, y_scaled, wqi_raw = build_dataset(csv)
print('samples:', len(X), '| WQI std: %.3f' % wqi_raw.std())

X_tr, X_te, y_tr, y_te = train_test_split(X, y_scaled.ravel(), test_size=0.2, random_state=SEED)
print('train/test:', len(X_tr), len(X_te))

model = StackingRegressor(
    estimators=[('rf', RandomForestRegressor(n_estimators=200, max_depth=12, random_state=SEED, n_jobs=1)),
                ('et', ExtraTreesRegressor(n_estimators=200, max_depth=12, random_state=SEED, n_jobs=1)),
                ('gbr', GradientBoostingRegressor(n_estimators=100, learning_rate=0.05, max_depth=3, random_state=SEED))],
    final_estimator=Ridge(alpha=0.1), n_jobs=1)
model.fit(X_tr, y_tr)
p = model.predict(X_te)
res = {'model': 'Stacked ensemble', 'R2': r2_score(y_te, p),
       'RMSE': float(np.sqrt(mean_squared_error(y_te, p))), 'MAE': mean_absolute_error(y_te, p),
       'n_train': len(X_tr), 'n_test': len(X_te), 'split': 'random 80:20, seed 42'}
print(json.dumps(res, indent=2))
json.dump(res, open('../results/stacked_results.json', 'w'), indent=2)
