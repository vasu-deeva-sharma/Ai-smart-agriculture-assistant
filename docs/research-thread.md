# Research thread: lab-to-field confidence gate

## Project context

The project abstract describes an integrated farmer assistant: disease detection, crop and fertilizer guidance, irrigation, weather, sensors, and multilingual chat. Review 2 selects one falsifiable contribution inside that wider product: calibrate a leaf classifier on a small, held-out field split, then abstain before retrieval when confidence is below a threshold. The intended comparison is PlantVillage (lab images) to PlantDoc (field images), with FP32 and INT8 logits evaluated separately.

## Implemented now

`research/calibrated_gate.py` provides two model-independent functions:

- `fit_temperature(logits, labels)` minimizes multiclass negative log-likelihood over a bounded one-dimensional search for a positive scalar temperature.
- `gate_prediction(logits, temperature, threshold)` returns `action="advise"` with a class index when calibrated confidence meets the threshold, or `action="ask"` with the top two class indices otherwise.

Temperature scaling preserves the top class for positive temperatures. The implementation accepts logits, so it can later be used with either floating-point or quantized model outputs. It has no third-party runtime dependencies. Unit tests use synthetic logits only.

`python -m app.server` serves the Fieldwise dashboard on loopback and exposes this gate at `POST /api/v1/gate`. The route accepts JSON logits, temperature, and threshold, validates the request, and never reads repository files outside the public dashboard assets. `GET /api/v1/health` reports that model inference is not configured.

## Not established

- No disease model, PlantVillage/PlantDoc loader, label map, calibration indices, or RAG advisor is in this repository yet.
- No value for temperature or confidence threshold has been measured on project data.
- The fit procedure uses the labels supplied to it; the caller must provide only the calibration split. It does not create or enforce a train/calibration/test split.
- The caller supplies the confidence threshold; threshold selection at matched coverage and the deck's ECE, risk-coverage, and wrong-advice comparisons remain to implement.
- An abstention currently returns class indices. A farmer-facing, multilingual retake-photo prompt and candidate labels still need to be connected.

## Before the first dataset experiment

The Review 2 deck says to commit a dated prediction before running experiments. The deck's P1-P3 estimates are marked draft, so the team should confirm or revise them and commit the dated prediction first. Then document dataset versions, the shared label map, a disjoint calibration/test split, and the evaluation protocol. Do not use test labels to fit temperature or choose the threshold.

The hypotheses and thresholds remain unconfirmed here; this note records the implementation boundary, not experimental evidence.
