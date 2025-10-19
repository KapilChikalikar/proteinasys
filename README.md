
# Protein Analysis Demo (Enhanced)

This repository contains a small protein analysis demo with:
- Biopython-based feature calculations when available (mw, pI, aromaticity, instability index)
- OpenAI annotation helper to produce descriptive annotations for sequences (requires API key)
- Flask UI to browse sequences and view plots
- Example sequences and plots

## Run locally (recommended)
1. Create a virtual environment and install requirements:
```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```
2. Run the main analysis (produces output/ and static/):
```bash
python main.py
```
3. Run the Flask app:
```bash
export FLASK_APP=app.py
export OPENAI_API_KEY="sk-..."
flask run
# or run directly
python app.py
```

## OpenAI annotation usage
Use `openai_integration.annotate_sequence(sequence)` after setting `OPENAI_API_KEY` env var or passing `api_key` argument.
Be careful to not commit your API keys to the repo; use GitHub Secrets for CI.

## Git / GitHub
To prepare and push to GitHub (replace `<your-repo-url>`):
```bash
git init
git add .
git commit -m "Enhanced protein analysis demo with Flask and OpenAI helper"
git branch -M main
git remote add origin <your-repo-url>
git push -u origin main
```

## Notes
- The OpenAI call is included as an example. Running it will consume API credits.
- Biopython improves many of the calculations but is optional (the code falls back to heuristics).
