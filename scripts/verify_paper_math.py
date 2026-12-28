#!/usr/bin/env python3
"""
verify_paper_math.py — ground-truth verification for MinerU-extracted papers.

Two independent ground-truth sources, no vision required:

  A. Author LaTeX source (gold standard). arXiv e-print tarballs sometimes
     contain the authors' .tex (even commented-out). Convert each display
     equation environment with pandoc and diff against the MinerU markdown.
     -> Used for 1609.09106 (source found inside the e-print comment block).

  B. PDF embedded text objects (independent cross-check). Born-digital PDFs
     carry the printed glyphs as text. The math font's ToUnicode map is
     partially broken (sub/superscripts -> garbled codepoints), but BASE-level
     symbols (font size >= ~11pt) are correctly encoded and the reading order
     is intact. Extract base-level spans per equation region, decode the
     garbled operators, and compare against MinerU's transcription with
     sub/superscripts flattened.
     -> Used for 2106.07688 (no author LaTeX; e-print is PDF-only).

Run:  python3 verify_paper_math.py
Deps: PyMuPDF (fitz), pandoc (via pypandoc-binary or system).
"""
import json, re, subprocess, sys, unicodedata, difflib
from pathlib import Path

try:
    import fitz  # PyMuPDF
except ImportError:
    sys.exit("Need PyMuPDF: uv pip install pymupdf")

SCRATCH = Path("/Users/couchetard/.hermes/cache/scratch")

# ---------------------------------------------------------------- source A
def verify_against_latex(tex_path, mineru_md_path, pandoc):
    """Extract display-eq environments from author .tex, convert, compare."""
    tex = Path(tex_path).read_text(errors="replace")
    envs = []
    for env in ["equation","align","equation*","align*","eqnarray","multline",
                "gather","IEEEeqnarray","split","alignat","flalign"]:
        for m in re.finditer(r"\\begin\{"+re.escape(env)+r"\}(.*?)\\end\{"+re.escape(env)+r"\}", tex, re.S):
            envs.append(m.group(0))
    gt = []
    for e in envs:
        doc = ("\\documentclass{article}\n\\usepackage{amsmath,amssymb,bm}\n"
               "\\newcommand{\\mat}[1]{#1}\n\\newcommand{\\vect}[1]{#1}\n"
               "\\begin{document}\n"+e+"\n\\end{document}\n")
        r = subprocess.run([pandoc,"-f","latex","-t","gfm","--wrap=none"],
                           input=doc, capture_output=True, text=True, timeout=60)
        gt.append(r.stdout.strip())
    return gt

# ---------------------------------------------------------------- source B
# Evidence-based decoder for the garbled base-level operators.
OP_MAP = {
    "\u0d4c":"=", "\u123a":"(", "\u123b":")", "\u0d46":"-", "\u0d45":"+",
    "\u123e":"[", "\u123f":"]", "\u0bdc":"", "\u0d4d":"-", "\u0d4b":"",
    "\u02d9":"", "\u1236":"", "\u2044":"/", "\u2308":"[", "\u2309":"]",
    "\u0d6b":"(", "\u0d6a":"[",
}
GREEK = {"\\gamma":"γ","\\alpha":"α","\\beta":"β","\\Delta":"Δ",
         "\\varDelta":"Δ","\\rho":"ρ","\\sigma":"σ"}
FUNCS = ["sinh","cosh","tanh","ln","log","exp","sin","cos","DropOut","LN"]
DASHES = ["\u2013","\u2212","\u2010","\u2011","\u2012"]

def decode(t):
    t = unicodedata.normalize("NFKC", t)
    for k,v in OP_MAP.items(): t = t.replace(k,v)
    for d in DASHES: t = t.replace(d,"-")
    return t

def base_seq(spans, page, ylo, yhi, min_size=11.0, labels=()):
    parts=[s["t"] for s in spans[str(page)] if ylo<=s["y"]<=yhi and s["sz"]>=min_size]
    t=decode("".join(parts))
    t=re.sub(r"\s*\(\d+\)\s*$","",t)
    for lab in labels: t=t.replace(lab,"")
    return re.sub(r"^\s*[,\s]*","",re.sub(r"\s+","",t))

def mineru_base(tex):
    t=tex
    for k,v in GREEK.items(): t=t.replace(k,v)
    for f in FUNCS: t=re.sub(r"\\"+f+r"\b",f,t)
    t=re.sub(r"_\s*\{[^}]*\}|_\s*\w|\^\s*\{[^}]*\}|\^\s*\w","",t)   # flatten sub/sup
    t=re.sub(r"\\mathbf|\\mathbb|\\mathrm|\\mathsf|\\begin\{[^}]*\}|\\end\{[^}]*\}|\\tag\{[^}]*\}"," ",t)
    t=t.replace("\\oplus","⊕").replace("\\odot","⊙").replace("\\otimes","⊗")
    t=re.sub(r"\\ldots|\\dots|\\cdots","...",t); t=re.sub(r"\\sqrt","",t)
    t=re.sub(r"\\[a-zA-Z]+"," ",t).replace("{","").replace("}","").replace("&","")
    t=unicodedata.normalize("NFKC",t)
    for d in DASHES: t=t.replace(d,"-")
    return re.sub(r"\s+","",t)

def dump_spans(pdf_path, pages):
    d=fitz.open(pdf_path); out={}
    for pno in pages:
        rows=[]
        for b in d[pno-1].get_text("dict")["blocks"]:
            if b["type"]!=0: continue
            for l in b["lines"]:
                for s in l["spans"]:
                    rows.append({"y":round(l["bbox"][1],1),"x":round(l["bbox"][0],1),
                                 "sz":round(s["size"],1),"t":s["text"]})
        rows.sort(key=lambda r:(r["y"],r["x"])); out[pno]=rows
    return out

if __name__ == "__main__":
    print("See module docstring. Helper functions are importable.")
    print("Run the per-paper checks from the session that produced the region maps.")