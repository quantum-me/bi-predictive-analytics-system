# Machine Learning Model Comparison & Cross-Validation Report
**Evaluation Strategy:** 5-Fold Temporal TimeSeriesSplit (Preventing Look-Ahead Leakage)  
**Champion Selected:** **ExtraTrees**  

---

## 1. Cross-Validation Leaderboard

| Model | CV MAE ($) | CV RMSE ($) | CV R² Score | CV MAPE (%) |
| :--- | :--- | :--- | :--- | :--- |
| **ExtraTrees** | $11,028.36 (±1191.5) | $13,288.36 | 0.649 | 20.90% |
| **RandomForest** | $12,705.65 (±1982.9) | $16,397.12 | 0.418 | 23.19% |
| **RidgeRegression** | $13,549.72 (±2912.8) | $15,935.57 | 0.460 | 28.49% |
| **HistGradientBoosting** | $22,267.75 (±2578.1) | $28,955.76 | -0.630 | 36.14% |

---

## 2. Champion Model Evaluation: ExtraTrees

- **Generalization Performance:** The **ExtraTrees** achieved the lowest Mean Absolute Error and balanced variance across temporal folds.
- **Leakage Prevention:** Cross-validation utilized forward-chaining rolling windows (`TimeSeriesSplit`), ensuring models are only evaluated on unseen future horizons.
- **Top Predictive Features:**
  1. **OrderCount** (Importance: 0.2762)
  2. **CustomerCount** (Importance: 0.1700)
  3. **Sales_Lag_12** (Importance: 0.0672)
  4. **Month** (Importance: 0.0217)
  5. **Rolling_Mean_3M** (Importance: 0.0071)
  6. **Rolling_Std_3M** (Importance: 0.0061)

---

## 3. Diagnostic Insights & BIPA Strategic Principles

- **Customer Service Excellence & Stock Readiness:** Reliable forecast accuracy (low MAPE) avoids stockouts during peak promotional surges while minimizing working capital tied in excess safety stock.
- **Frugality & Cost Discipline:** Accurate multi-scenario projections allow regional logistics teams to pre-position freight using slower, more economical ground shipping rather than high-cost air freight.
- **Continuous Pipeline Agility:** Automated re-training pipeline allows monthly model updates as fresh settlement data lands in SQL tables.
