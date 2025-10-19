"""
Simple Flask UI to browse example protein sequences and view plots.
Run: export FLASK_APP=app.py && flask run
"""
from flask import Flask, render_template_string, send_from_directory, request, redirect, url_for
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from main import build_summary_dataframe, example_seqs, save_plots_and_csv

app = Flask(__name__)
OUT = Path("output")

TEMPLATE = """
<!doctype html>
<title>Protein Analysis Demo</title>
<h1>Protein Analysis Demo</h1>
<p>Select a protein to view details and composition plot.</p>
<ul>
  {% for r in rows %}
    <li><a href="{{ url_for('view_protein', name=r['name']) }}">{{ r['name'] }}</a> — length: {{ r['length'] }}, MW: {{ r.get('molecular_weight_Da') }}</li>
  {% endfor %}
</ul>
<p><a href="{{ url_for('plots') }}">View global plots (length vs hydrophobicity)</a></p>
"""

DETAIL_TEMPLATE = """
<!doctype html>
<title>{{ name }}</title>
<h1>{{ name }}</h1>
<p>Sequence: <code>{{ seq }}</code></p>
<p>Length: {{ length }}</p>
<p>Molecular weight (Da): {{ mw }}</p>
<img src="{{ url_for('static', filename=composition_img) }}" alt="composition">
<p><a href="{{ url_for('index') }}">Back</a></p>
"""

@app.route("/")
def index():
    df = build_summary_dataframe(example_seqs)
    rows = df.to_dict(orient="records")
    # ensure plots exist
    save_plots_and_csv(df, OUT)
    return render_template_string(TEMPLATE, rows=rows)

@app.route("/protein/<name>")
def view_protein(name):
    df = build_summary_dataframe(example_seqs)
    row = df[df['name'] == name].iloc[0]
    comp_img = f"composition_{df.iloc[0]['name']}.png"
    # For simplicity we show composition of top sequence; in a full app generate per-protein
    return render_template_string(DETAIL_TEMPLATE,
                                  name=row['name'],
                                  seq=row['sequence'],
                                  length=row['length'],
                                  mw=row.get('molecular_weight_Da'),
                                  composition_img=comp_img)

@app.route("/plots")
def plots():
    # serve scatter and composition images
    return f"""
    <h2>Global plots</h2>
    <img src="/static/length_vs_hydrophobicity.png"><br>
    <a href="/">Back</a>
    """

# static files are expected in ./output copied to ./static for Flask to serve convenience
@app.before_first_request
def prepare_static():
    OUT.mkdir(exist_ok=True)
    df = build_summary_dataframe(example_seqs)
    assets = save_plots_and_csv(df, OUT)
    static = Path("static")
    static.mkdir(exist_ok=True)
    # copy assets to static folder
    for v in assets.values():
        p = Path(v)
        tgt = static / p.name
        try:
            with open(p, "rb") as rf, open(tgt, "wb") as wf:
                wf.write(rf.read())
        except Exception:
            pass

if __name__ == "__main__":
    app.run(debug=True, port=5000)
