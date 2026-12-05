# validate

validate_extension.py: an independent rebuild from PROTOCOL.md that imports nothing from src/ or scripts/. It recomputes 4 of the 6 metrics from the raw outputs, checks the verdict, runs 6 planted-corruption tests, and writes results/extension-validation.json (it refuses to overwrite that file).
