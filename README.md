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

The research models are **not** deployed on the prototype, because they need inputs (BOD, COD, TSS, DO, nutrients) that the four sensors cannot provide. Section 5.5.2 of the report tests the prototype's estimation assumptions against the research data and documents what is needed (paired lab calibration) before the two stages can be joined.

## Repository structure

```
.
├── notebooks/            # Colab/Jupyter notebooks, run in numbered order
├── data/
│   ├── raw/              # original dataset
│   └── processed/        # cleaned / engineered data
├── models/               # saved trained models
├── results/              # metrics tables and figures used in the report
│   └── figures/
├── firmware/
│   ├── arduino_uno/      # sensor acquisition + relay control sketch
│   └── esp32_dashboard/  # ESP32 web server + dashboard (HTML/JS inside .ino)
├── docs/                 # report PDF, block diagram, screenshots
│   └── images/
├── requirements.txt
└── README.md
```

## Research stage: results

Errors are on the normalised WQI scale (0 to 1), test set.

| Model | R² | RMSE | MAE |
|---|---|---|---|
| LSTM | TODO | TODO | TODO |
| GRU | TODO | TODO | TODO |
| BiLSTM | TODO | TODO | TODO |
| BiGRU | TODO | TODO | TODO |
| **Stacked ensemble** | **0.956** | **0.0247** | **0.0198** |

Reuse classifier: TODO accuracy / precision / recall / F1.

Simulated aeration (ON below 5 mg/L, OFF above 7 mg/L): about 64.98% less aerator run-time than continuous aeration (simulation on generated DO values, not measured on hardware).

> Note: five of the nine model inputs were generated from formulas of the others and the WQI target is a weighted formula of all nine, so these scores show that the pipeline works, not equal accuracy on real STP water.

## How to run the notebooks

```bash
git clone <this-repo-url>
cd <repo-folder>
pip install -r requirements.txt
jupyter notebook notebooks/
```
Or open each notebook in Google Colab and upload the dataset to `data/raw/` first.

| # | Notebook | Purpose |
|---|---|---|
| 1 | `01_data_preparation.ipynb` | TODO: cleaning, synthetic parameters, WQI target |
| 2 | `02_wqi_models.ipynb` | TODO: LSTM/GRU/BiLSTM/BiGRU + stacked ensemble |
| 3 | `03_reuse_classifier.ipynb` | TODO: binary reuse classification |
| 4 | `04_aeration_simulation.ipynb` | TODO: DO-threshold controller simulation |
| 5 | `05_validate_prototype_assumptions.ipynb` | TODO: COD vs TSS regression, BOD/COD ratio check |

## Prototype

**Hardware:** Arduino (UNO/Nano, confirm), ESP32, pH sensor, DS18B20 temperature sensor, TDS sensor, turbidity module, relay module, DC air pump with air stone, six plastic tanks holding samples from the six stages of the college STP.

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

**Wi-Fi credentials:** the firmware uses placeholders. Set your own SSID and password locally and do not commit them.

## Limitations

- No DO sensor; aeration on hardware is turbidity-based, DO-based control is simulation only.
- Turbidity module gives 5 classes, not NTU.
- No paired sensor/lab measurements, so estimation equations are assumed, not calibrated.
- Dashboard is local (ESP32); no cloud history, alerts or anomaly detection yet.

## Future work

Lab calibration (30+ samples, APHA methods), retraining on sensor-compatible inputs, deploying the model on the dashboard, DO sensing with closed-loop aeration, numeric turbidity (NTU), history/alerts/anomaly detection.

## Report

Full report: `docs/CPG39_Report.pdf`
