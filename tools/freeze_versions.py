"""Print exact installed versions for requirements.txt.

Run this in Colab AFTER cell 2 of either notebook, then paste the output over
requirements.txt. Do this before minting the Zenodo DOI so the archived record
records the environment that produced the published results.
"""
import importlib, sys

PACKAGES = [
    ("rdkit", "rdkit"), ("Bio", "biopython"),
    ("chembl_webresource_client", "chembl_webresource_client"),
    ("py3Dmol", "py3Dmol"), ("meeko", "meeko"), ("vina", "vina"),
    ("gemmi", "gemmi"), ("umap", "umap-learn"), ("sklearn", "scikit-learn"),
    ("numpy", "numpy"), ("pandas", "pandas"),
    ("matplotlib", "matplotlib"), ("openpyxl", "openpyxl"),
]

print(f"# python {sys.version.split()[0]}")
for module, dist in PACKAGES:
    try:
        m = importlib.import_module(module)
        v = getattr(m, "__version__", None)
        if v is None:
            from importlib.metadata import version
            v = version(dist)
        print(f"{dist}=={v}")
    except Exception as e:
        print(f"# {dist}: not importable ({e.__class__.__name__})")
