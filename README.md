# AI-Smart-Agriculture-Assistant
**AI Smart Agriculture Assistant** — An integrated AI platform combining ML, Computer Vision, IoT, and LLMs for crop disease detection, crop/fertilizer recommendations, irrigation planning, weather-aware advisory, and a multilingual chatbot — unifying fragmented farming tools into one decision-support system for smarter, sustainable agriculture.


🌱 AI Smart Agriculture Assistant

An integrated AI-powered decision-support platform for farmers — combining Machine Learning, Computer Vision, IoT, and Large Language Models into a single, unified system.

📌 Overview

Agriculture remains one of the most vital yet challenged sectors of the global economy. Farmers routinely face unpredictable weather, crop diseases, pest infestations, inefficient irrigation, and overuse of fertilizers/pesticides — all of which reduce productivity, raise costs, and harm the environment.

Most existing agri-tech solutions solve only one of these problems at a time, forcing farmers to juggle multiple disconnected apps. AI Smart Agriculture Assistant solves this by unifying disease detection, crop planning, resource recommendations, and farmer communication into one intelligent platform.

❗ Problem Statement

Existing agricultural applications typically address individual problems in isolation — e.g., only crop disease detection, or only irrigation management. This fragmented approach forces farmers to rely on multiple independent tools, leading to inconsistent, delayed, and poorly informed decision-making — especially harmful for farmers with limited technical literacy or resources.

💡 Research Gap & Innovation

There is currently no widely accessible, unified platform that integrates Computer Vision + Machine Learning + IoT + Weather Intelligence + LLMs into a single decision-support system tailored for farmers. This project fills that gap by delivering a single, cohesive, multilingual assistant covering the full farming decision lifecycle.

✨ Key Features
Feature	Description
🍃 Crop Disease Detection	Computer vision-based analysis of leaf images to detect diseases early and reduce crop loss.
🌾 Crop Recommendation	ML-driven suggestions for the most suitable crops based on soil composition and climatic data.
🧪 Fertilizer Recommendation	Data-driven fertilizer guidance to optimize yield and minimize overuse.
💧 Irrigation Prediction	Smart irrigation scheduling based on soil and weather conditions.
⛅ Weather-Aware Advisory	Real-time weather integration for proactive farm planning.
🐛 Pest Detection & Early Warnings	Alerts farmers to potential pest attacks and disease outbreaks before they spread.
💬 Multilingual AI Chatbot	LLM-powered assistant that answers agriculture-related queries in natural, local language.
📡 IoT Sensor Integration	Real-time field data (soil moisture, temperature, etc.) feeding directly into the AI models.

🏗️ Tech Stack

Update this section with your finalised stack.

AI/ML: Python, TensorFlow / PyTorch, Scikit-learn
Computer Vision: OpenCV, CNN-based models
LLM / Chatbot: LLM API integration (e.g., OpenAI/Anthropic), LangChain
IoT: Sensor data pipelines (soil moisture, temperature, humidity)
Backend: Flask / FastAPI / Node.js
Frontend: React.js
Database: MongoDB / PostgreSQL
Weather Data: Third-party weather API integration

🏛️ System Architecture

             ┌────────────────────┐
             │   IoT Sensors /     │
             │  Weather API Feed   │
             └─────────┬───────────┘
                        │
             ┌──────────▼───────────┐
             │   Data Processing &   │
             │   ML/CV Inference     │
             │  Engine (Disease,     │
             │  Crop, Fertilizer)    │
             └──────────┬───────────┘
                        │
             ┌──────────▼───────────┐
             │   LLM-Powered         │
             │  Multilingual Chatbot │
             └──────────┬───────────┘
                        │
             ┌──────────▼───────────┐
             │   Unified Web/App     │
             │      Interface        │
             └────────────────────────┘

Expected Outcomes

Improved crop yield through timely, data-driven recommendations
Reduced resource wastage (water, fertilizer, pesticides)
Lower operational costs for farmers
Early detection and prevention of disease/pest outbreaks
Model performance evaluated via accuracy, precision, recall, and F1-score
Positive real-world usability and farmer satisfaction

References

R. Chin, C. Catal, and A. Kassahun, "Plant Disease Detection Using Drones in Precision Agriculture," Precision Agriculture, vol. 24, no. 6, pp. 1663–1682, 2023.
M. Jung et al., "Construction of Deep Learning-Based Disease Detection Model in Plants," Scientific Reports, vol. 13, Article 8901, 2023.
M. Francisco, F. Ribeiro, J. Metrôlho, and R. Dionísio, "Algorithms and Models for Automatic Detection and Classification of Diseases and Pests in Agricultural Crops: A Systematic Review," Applied Sciences, vol. 13, no. 8, 4720, 2023.
M. Shoaib et al., "An Advanced Deep Learning Models-Based Plant Disease Detection: A Review of Recent Research," Frontiers in Plant Science, vol. 14, 2023.
J. Omara et al., "A Field-Based Recommender System for Crop Disease Detection Using Machine Learning," Frontiers in Artificial Intelligence, vol. 6, 2023.

## Working prototype: Fieldwise

The repository now includes a small, dependency-free browser prototype for one part of the proposed assistant: a farmer-facing field dashboard with an interactive irrigation planner. It uses editable sample readings for soil moisture, rain chance, air temperature, and plot area. The rule-based suggestion updates when the farmer submits the form.

### Run locally

Open `index.html` in a browser. No build step, API key, or package install is needed.

### Current scope

- Responsive dashboard layout with sample crop and field readings.
- Irrigation planning demo that accounts for soil moisture, rain chance, temperature, and plot area.
- A first-pass farmer workflow to make the broader project idea tangible.

This prototype does not connect to sensors, weather services, a trained ML model, or an LLM. Its thresholds and water estimates are illustrative UI logic only, not validated agronomic recommendations. The next step is to agree on a target crop, region, trusted agronomic guidance, and data sources before treating recommendations as real advice.

## Research thread: calibrated vision-to-advice gate

The Review 2 research direction is narrower than the full platform: test whether temperature-scaled classifier confidence can stop uncertain leaf-disease predictions from being passed to a retrieval-augmented advisor. The dependency-free Python prototype in [`research/calibrated_gate.py`](research/calibrated_gate.py) fits a temperature from labeled calibration logits and either returns the predicted class or abstains with the top two candidates. It does not load a model, images, or datasets.

Run its unit checks with `python -m unittest discover -s tests -v`. They use synthetic inputs to check the calibration and gate logic; they are not model results. Before a dataset experiment, confirm and commit the dated prediction and lock disjoint calibration and test splits. The research scope and remaining work are in [`docs/research-thread.md`](docs/research-thread.md).

### Run the local application

Use Python 3.9 or newer; the app server and gate use only the standard library.

```bash
python -m app.server
```

Open `http://127.0.0.1:8000`. The server exposes `GET /api/v1/health` and `POST /api/v1/gate`. The gate accepts JSON containing a one-dimensional `logits` array, a positive `temperature`, and a `threshold` from 0 to 1. It returns an `advise` decision with a class index or an `ask` decision with the top two indices. The dashboard is served locally; a disease model and image-upload flow are not connected yet.

