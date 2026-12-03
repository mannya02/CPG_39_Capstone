# AI-Driven IoT-Based Intelligent Sewage Treatment Plant
### Predictive Monitoring and Energy-Optimized Control

Capstone Project (CPG No. 39), BE Fourth Year COSE/EEC, Thapar Institute of Engineering and Technology, Patiala
Mentor: Dr. Anju Bala, Professor, CSED

**Team:** Mannya Soni (102316067), Pranav Sharma (102316087), Aditya Gupta (102316132), Aastha (102369004), Shiwam Mangla (102319031)

---

## Overview

The project has two connected stages.

1. **Research stage (offline, Python/Colab).** A 33,816-record dataset was prepared and used to train LSTM, GRU, BiLSTM, BiGRU and a stacked ensemble (Random Forest, Extra Trees, Gradient Boosting, Ridge meta-learner) for Water Quality Index (WQI) prediction. A binary water-reuse classifier and a simulated DO-based aeration controller were also studied.
2. **Prototype stage (hardware).** Four low-cost sensors (pH, temperature, TDS, turbidity) on an Arduino send data to an ESP32 that hosts a live browser dashboard. TSS, COD and BOD are *indicative estimates* from the turbidity class, and a four-parameter weighted WQI is computed with a five-class label. A relay-driven air pump handles aeration in one tank.

The research models are **not** deployed on the prototype, because they need inputs (BOD, COD, TSS, DO, nutrients) that the four sensors cannot provide. The project report (submitted separately) tests the prototype's estimation assumptions against the research data and documents what is needed (paired lab calibration) before the two stages can be joined.

## Repository structure

```
.
├── notebooks/
│   ├── 01_wqi_models_stacked_and_rnn.ipynb      # WQI target, stacked ensemble, LSTM/GRU/BiLSTM/BiGRU
│   ├── 02_reuse_classifier_and_aeration.ipynb   # binary reuse classifier, DO-threshold aeration simulation
│   └── archive/                                  # early exploratory notebooks (not used in the report)
├── src/                  # clean, seeded scripts that reproduce the report numbers
│   ├── common.py
│   ├── train_stacked.py
│   ├── train_rnn.py
│   ├── simulate_aeration.py
│   └── validate_assumptions.py
├── data/                 # dataset NOT included (provided by the mentor), see data/README.md
├── results/              # JSON outputs of the scripts
├── firmware/
│   ├── arduino_uno/      # UART protocol note (sketch not available)
│   └── esp32_dashboard/  # ESP32 web server + dashboard
├── requirements.txt
└── README.md
```

## Research stage: results

All numbers below are produced by the scripts in `src/` (fixed seed 42) on the nine-parameter research data
(33,816 records; every second record used = 16,908 samples). Errors are on the normalised WQI scale (0 to 1).

| Model | Split | R² | RMSE | MAE |
|---|---|---|---|---|
| LSTM | chronological 80:20 (13,518 / 3,380 sequences) | 0.8656 | 0.0289 | 0.0217 |
| GRU | same | 0.8502 | 0.0305 | 0.0230 |
| BiLSTM | same | 0.8526 | 0.0303 | 0.0229 |
| BiGRU | same | 0.8621 | 0.0293 | 0.0219 |
| **Stacked ensemble** | random 80:20 (13,526 / 3,382 samples) | **0.9562** | **0.0247** | **0.0198** |

Notes:
- The recurrent models use 10-step sequences, 10 epochs, Adam, batch size 32; the stacked ensemble uses random splitting. The two splits differ, so the comparison is approximate. Differences among the four recurrent models are small and should not be read as a ranking.
- The WQI target is a weighted formula of all nine inputs plus Gaussian noise (std 1.5). Five of the nine inputs (Temp, DO, Ammonia, TN, TP) are generated from formulas, and the noise limits the best possible R² to about 0.958, so the stacked score is close to that ceiling. These results show that the pipeline works, not equal accuracy on real STP water.

**Reuse classifier** (notebook 02, balanced set of 7,205 records, binary target): accuracy 0.9910, precision 0.9911, recall 0.9910, F1 0.9910 (weighted). The class label is derived from the WQI, which is computed from the same inputs, so this measures how well the models learn that formula.

**Simulated aeration** (`src/simulate_aeration.py`): DO threshold control (ON below 5 mg/L, OFF above 7 mg/L, hysteresis in between) on the 33,816 generated DO values at 15-minute steps ran the aerator 4,920.75 h against 8,454 h for continuous aeration, a run-time saving of 41.79%. DO is synthetic and no pump power is assumed, so this is a run-time comparison, not a measured energy saving.

**Checks on the prototype's estimation assumptions** (`src/validate_assumptions.py`): COD vs TSS gives COD = 49.53 + 0.007 × TSS (R² ≈ 0.000, Pearson r = 0.016), so the dashboard's COD = 52.5 + 1.81 × TSS is not supported. BOD/COD has median 0.198 (IQR 0.198 to 0.231) and five exact values cover 72.2% of records, so 0.25 is not supported either and the ratios look derived rather than measured.

## How to run

```bash
pip install -r requirements.txt
cd src
python train_stacked.py ../data/processed/my_data.csv
python train_rnn.py ../data/processed/my_data.csv
python simulate_aeration.py ../data/processed/my_data.csv
python validate_assumptions.py ../data/processed/my_data.csv
```

The notebooks were run in Google Colab and contain their original outputs (notebook 02 also calls helper scripts that are not included; its classifier and aeration cells are self-contained).

## Prototype

**Hardware:** Arduino (confirm model: UNO or Nano), ESP32, pH sensor, DS18B20 temperature sensor, TDS sensor, turbidity module, relay module, DC air pump with air stone, six plastic tanks holding samples from the six stages of the college STP.

**Note:** only the ESP32 firmware is included in this repository; the Arduino sensor-acquisition sketch is not available (see `firmware/arduino_uno/README.md`).

**Data flow:** sensors → Arduino → UART (9600 baud, one CSV line `temperature,tds,turbidity,pH`) → ESP32 → Wi-Fi → browser dashboard (refreshes every second via `/data`).

**Formulas used on the dashboard** (all computed in the browser):

- Turbidity class → TSS (mg/L): Excellent 7, Good 10, Moderate 36, Poor 48, Very Dirty 136
- COD = 52.5 + 1.81 × TSS
- BOD = 0.25 × COD
- WQI = 0.30·Q_pH + 0.15·Q_temp + 0.20·Q_TDS + 0.35·Q_turbidity
  - Q_pH = (pH − 7)/1.4 × 100 for pH ≥ 7, else (7 − pH)/0.5 × 100
  - Q_temp = T/30 × 100, Q_TDS = TDS/2100 × 100
  - Q_turbidity: Excellent 10, Good 30, Moderate 60, Poor 100, Very Dirty 150
- WQI class: ≤25 Excellent, ≤50 Good, ≤75 Poor, ≤100 Very Poor, >100 Unsuitable

TSS, COD and BOD are **indicative only**. Testing on the research dataset found no usable TSS-COD relationship (R² ≈ 0.00) and a BOD/COD ratio that comes from data preparation, so laboratory calibration is the key next step.

**Wi-Fi credentials:** the firmware uses placeholders (`YOUR_WIFI_SSID`, `YOUR_WIFI_PASSWORD`). Set your own before uploading and do not commit them.

## Limitations

- No DO sensor; aeration on hardware is turbidity-based, DO-based control is simulation only.
- Turbidity module gives 5 classes, not NTU.
- No paired sensor/lab measurements, so estimation equations are assumed, not calibrated.
- Dashboard is local (ESP32); no cloud history, alerts or anomaly detection yet.

## Future work

Lab calibration (30+ samples, APHA methods), retraining on sensor-compatible inputs, deploying the model on the dashboard, DO sensing with closed-loop aeration, numeric turbidity (NTU), history/alerts/anomaly detection.

