# Fieldwise prototype notes

## What this demonstrates

Fieldwise is a static front-end sketch of the proposed farmer decision-support assistant. It demonstrates a single workflow: review field readings, adjust sample inputs, and see a simple irrigation suggestion. The moisture and rain thresholds and the estimated water volume are placeholders for validating the interaction, not researched recommendations.

## Decision rules in the demo

- Rain chance of 60% or higher: suggest waiting and checking the soil again.
- Otherwise, soil moisture of 55% or higher: suggest no watering.
- Otherwise: suggest a base estimate of 14 mm, or 18 mm below 20% moisture; add 2 mm at 32°C or higher.
- Convert the estimate to kilolitres using `millimetres × hectares × 10`.

These rules deliberately use only the inputs visible in the planner. They do not account for soil texture, crop-specific needs, growth stage, irrigation method, evapotranspiration, sensor calibration, or forecast accuracy.

## A sensible path beyond the sketch

1. Choose a target crop and region, then agree with an agronomist on the first recommendation and its limits.
2. Identify a trusted weather source and define how location, timestamps, and missing readings are handled.
3. Connect one sensor type and validate its readings against field measurements before using it for decisions.
4. Evaluate any crop or disease models on representative local data before adding their output to the farmer workflow.
5. Add language and accessibility checks with intended users before field deployment.
