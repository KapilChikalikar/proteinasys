"""
OpenAI annotation helper for protein sequences.
Requires OPENAI_API_KEY in environment (or pass api_key to the function).
This file provides a function `annotate_sequence` that returns a short annotation
for a given protein sequence using the OpenAI API.
"""
import os
import openai

def annotate_sequence(sequence, model="gpt-4o-mini", api_key=None):
    """
    Annotate a protein sequence. This function does NOT call the API here in the demo
    environment; when you run locally, set OPENAI_API_KEY env var or pass api_key.
    """
    key = api_key or os.getenv("OPENAI_API_KEY")
    if not key:
        raise ValueError("No OpenAI API key provided. Set OPENAI_API_KEY environment variable.")
    openai.api_key = key
    prompt = f\"\"\"You are a bioinformatics assistant. Provide a concise annotation (3-6 lines) for the following protein sequence: {sequence}
Return: a short paragraph describing composition highlights, likely localization or properties (hydrophobic, membrane, acidic), and suggested analyses to run next.\"\"\"
    # This uses the Chat Completions API if available in your openai package version.
    resp = openai.ChatCompletion.create(
        model=model,
        messages=[{"role":"system","content":"You are a helpful bioinformatics assistant."},
                  {"role":"user","content":prompt}],
        max_tokens=200,
        temperature=0.2
    )
    return resp.choices[0].message.content.strip()
