---
type: verification-profile
status: draft
---

# Verification profile

## Run

Run from the project folder.

```
python pipeline.py
```

## Outputs map

| Output | Where it lives | What proves it right |
|---|---|---|
| Estimation log | `attempts.csv` | One row per specification tried |
| Study report | `report.txt` | Compare with the log and the weighted difference in means |
