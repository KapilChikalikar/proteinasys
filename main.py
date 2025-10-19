"""
Protein analysis demo (enhanced)

Features:
- Uses Biopython's ProteinAnalysis when available for MW, pI, aromaticity, instability index.
- Falls back to simple residue-sum heuristics if Biopython not installed.
- Produces CSV summary and two plots (composition and length vs hydrophobicity).
- Exposes functions for OpenAI annotation integration (separate file openai_integration.py).
"""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import json

# Try to import Biopython's ProteinAnalysis
try:
    from Bio.SeqUtils.ProtParam import ProteinAnalysis
    BIOPY_AVAILABLE = True
except Exception:
    BIOPY_AVAILABLE = False

# Example sequences (can be replaced by FASTA loader)
example_seqs = {
    "Hemoglobin_alpha_human": "VLSPADKTNVKAAWGKVGATLAALGGGSAANVVV",
    "Myoglobin_human": "GLSDGEWQQVLNVWGKVEADIPGHGQEVLIRLFKSHPETLEKFDKFKHLK",
    "Random_synthetic": "MKTLLILAVAVVAGAVA",
    "Enzyme_fragment": "MKAILVVLLYTFATANADTQ"
}

# Kyte-Doolittle scale (for hydrophobicity)
kd_scale = {
    'A':1.8,'R':-4.5,'N':-3.5,'D':-3.5,'C':2.5,
    'Q':-3.5,'E':-3.5,'G':-0.4,'H':-3.2,'I':4.5,
    'L':3.8,'K':-3.9,'M':1.9,'F':2.8,'P':-1.6,
    'S':-0.8,'T':-0.7,'W':-0.9,'Y':-1.3,'V':4.2
}

def aa_composition(seq):
    seq = seq.upper()
    comp = {}
    total = 0
    for ch in seq:
        comp[ch] = comp.get(ch, 0) + 1
        total += 1
    percent = {aa: (count/total*100 if total>0 else 0) for aa,count in comp.items()}
    return comp, percent, total

def avg_hydrophobicity(seq):
    vals = [kd_scale[ch] for ch in seq.upper() if ch in kd_scale]
    return sum(vals)/len(vals) if vals else 0.0

def features_from_sequence(seq):
    seq = seq.upper()
    comp, perc, length = aa_composition(seq)
    avg_hydro = avg_hydrophobicity(seq)
    features = {
        "sequence": seq,
        "length": length,
        "avg_hydrophobicity": round(avg_hydro,3)
    }
    if BIOPY_AVAILABLE:
        pa = ProteinAnalysis(seq)
        features.update({
            "molecular_weight_Da": round(pa.molecular_weight(),2),
            "aromaticity": round(pa.aromaticity(),3),
            "instability_index": round(pa.instability_index(),3),
            "isoelectric_point": round(pa.isoelectric_point(),3)
        })
    else:
        # simple heuristics - approximate MW from residue averages and water loss
        aa_masses = {
            'A': 89.09,'R':174.20,'N':132.12,'D':133.10,'C':121.15,
            'E':147.13,'Q':146.15,'G':75.07,'H':155.16,'I':131.17,
            'L':131.17,'K':146.19,'M':149.21,'F':165.19,'P':115.13,
            'S':105.09,'T':119.12,'W':204.23,'Y':181.19,'V':117.15
        }
        mw = sum(aa_masses[ch] for ch in seq if ch in aa_masses)
        if length > 0:
            mw -= (length-1) * 18.015
        features["molecular_weight_Da"] = round(mw,2)
    return features

def build_summary_dataframe(seqs):
    rows = []
    for name, seq in seqs.items():
        feats = features_from_sequence(seq)
        feats["name"] = name
        rows.append(feats)
    df = pd.DataFrame(rows).sort_values("length", ascending=False).reset_index(drop=True)
    return df

def save_plots_and_csv(df, out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / "example_sequences_summary.csv"
    df.to_csv(csv_path, index=False)

    # composition for top (longest) sequence
    top = df.iloc[0]
    seq = top["sequence"]
    comp, perc, total = aa_composition(seq)
    aas = sorted(comp.keys())
    counts = [comp[a] for a in aas]
    plt.figure(figsize=(10,4))
    plt.bar(aas, counts)
    plt.title(f"Amino acid counts for {top['name']} (length={total})")
    plt.xlabel("Amino acid")
    plt.ylabel("Count")
    comp_path = out_dir / f"composition_{top['name']}.png"
    plt.tight_layout()
    plt.savefig(comp_path)
    plt.close()

    # scatter: length vs avg hydrophobicity
    plt.figure(figsize=(6,4))
    plt.scatter(df["length"], df["avg_hydrophobicity"])
    for i,row in df.iterrows():
        plt.annotate(row["name"], (row["length"], row["avg_hydrophobicity"]), textcoords="offset points", xytext=(5,5))
    plt.title("Protein length vs average hydrophobicity")
    plt.xlabel("Length (aa)")
    plt.ylabel("Average Kyte-Doolittle hydrophobicity")
    scatter_path = out_dir / "length_vs_hydrophobicity.png"
    plt.tight_layout()
    plt.savefig(scatter_path)
    plt.close()

    return {"csv": str(csv_path), "composition": str(comp_path), "scatter": str(scatter_path)}

if __name__ == "__main__":
    out = Path("output")
    df = build_summary_dataframe(example_seqs)
    print(df.to_string(index=False))
    assets = save_plots_and_csv(df, out)
    print("Saved assets:", assets)
