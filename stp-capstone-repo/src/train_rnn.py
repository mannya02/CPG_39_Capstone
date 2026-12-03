"""LSTM / GRU / BiLSTM / BiGRU on 10-step sequences, chronological 80:20 split, fixed seeds."""
import json, os, sys
os.environ.setdefault('TF_CPP_MIN_LOG_LEVEL', '2')
os.environ['TF_DETERMINISTIC_OPS'] = '1'
import numpy as np
import tensorflow as tf
from tensorflow.keras import Sequential, layers
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
from common import build_dataset, SEED

csv = sys.argv[1] if len(sys.argv) > 1 else '../data/processed/my_data.csv'
only = sys.argv[2].split(',') if len(sys.argv) > 2 else ['LSTM', 'GRU', 'BiLSTM', 'BiGRU']
SEQ, EPOCHS, BATCH = 10, 10, 32

X, y_scaled, _ = build_dataset(csv)
Xs = MinMaxScaler().fit_transform(X)
Xseq = np.array([Xs[i:i + SEQ] for i in range(len(Xs) - SEQ)])
yseq = np.array([y_scaled[i + SEQ] for i in range(len(Xs) - SEQ)])
split = int(0.8 * len(Xseq))
X_tr, X_te, y_tr, y_te = Xseq[:split], Xseq[split:], yseq[:split], yseq[split:]
print('train/test sequences:', len(X_tr), len(X_te))

def make(name):
    shape = (SEQ, Xs.shape[1])
    core = {'LSTM': lambda: layers.LSTM(64), 'GRU': lambda: layers.GRU(64),
            'BiLSTM': lambda: layers.Bidirectional(layers.LSTM(64)),
            'BiGRU': lambda: layers.Bidirectional(layers.GRU(64))}[name]()
    return Sequential([layers.Input(shape=shape), core, layers.Dense(1)])

path = '../results/rnn_results.json'
results = json.load(open(path)) if os.path.exists(path) else {}
for name in only:
    tf.keras.utils.set_random_seed(SEED)
    m = make(name)
    m.compile(optimizer='adam', loss='mse')
    m.fit(X_tr, y_tr, epochs=EPOCHS, batch_size=BATCH, verbose=0)
    p = m.predict(X_te, verbose=0)
    results[name] = {'R2': float(r2_score(y_te, p)),
                     'RMSE': float(np.sqrt(mean_squared_error(y_te, p))),
                     'MAE': float(mean_absolute_error(y_te, p)),
                     'n_train': len(X_tr), 'n_test': len(X_te),
                     'split': 'chronological 80:20, 10-step sequences, seed 42, 10 epochs'}
    print(name, {k: round(v, 4) for k, v in results[name].items() if isinstance(v, float)}, flush=True)
    json.dump(results, open(path, 'w'), indent=2)
