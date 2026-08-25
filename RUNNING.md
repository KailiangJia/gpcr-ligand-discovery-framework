# Running the notebooks

All three notebooks were written for Google Colab and follow the same pattern:
set a working folder, install, restart, re-mount, then run downward.

Read this before the first run — the start-up sequence has a step that is easy
to loop on.

| Notebook | Needs | Runtime |
|---|---|---|
| `hpla_docking_qsar_pipeline_v2.3.ipynb` | vina, rdkit, ChEMBL access | ~1 hour |
| `dhca_multipocket_pipeline_v1.0.1.ipynb` | vina, rdkit, P2Rank | ~1 hour |
| `cross_pipeline_consensus.ipynb` | rdkit only, reads the two Excel exports | seconds |

The consensus notebook is independent: it does no docking and trains nothing, so
it can be run on its own once both pipelines have produced their workbooks.

## The one thing that trips people up

The cells are labelled in their comments as "Cell 1", "Cell 2" and so on, but
**those labels are offset from the position in the notebook.** The first code
cell mounts Google Drive and carries no label, so:

| Position | Comment label | What it does |
|---|---|---|
| 1st code cell | *(none)* | Mounts Google Drive |
| 2nd code cell | `# Cell 1: Install` | Installs packages, downloads P2Rank |
| 3rd code cell | `# Cell 2: Imports` | Imports, run **after** restarting |

So when the install cell prints *"RESTART RUNTIME, then run Cell 2"*, it means
**the cell immediately below it** — not the second cell from the top.

Running the install cell a second time reinstalls everything and prints the same
restart message again, which is the loop.

## Start-up sequence

Every notebook begins with a `PROJECT` variable. Set it to your own folder
before running anything.

1. Run the **Drive mount** cell. Authorise when prompted.
2. Run the **install** cell. Wait for `Installed. RESTART RUNTIME`.
3. `Runtime` → **`Restart session`**.
   Do *not* use `Disconnect and delete runtime` — that wipes the filesystem and
   you lose the P2Rank download.
4. Run the **imports** cell (`# Cell 2: Imports`), then continue downward.
5. Ignore Colab's own "You must restart the runtime" banner after step 3. It
   appears after any `pip install` and is not relevant once you have restarted.

**Never run the install cell twice in the same session.**

## Check where you are

If you are unsure whether the install worked, run this in a new cell. It changes
nothing.

```python
import glob, os
print("cwd:", os.getcwd())
print("p2rank:", glob.glob('p2rank*/prank') or "NOT FOUND")
for m in ["rdkit", "vina", "meeko", "gemmi", "Bio", "sklearn"]:
    try:
        __import__(m)
        print(f"  {m}: ok")
    except ImportError:
        print(f"  {m}: MISSING")
```

- Everything `ok` and P2Rank found → skip the install, go to the imports cell.
- Anything `MISSING` → run the install once, restart once, come back here.
- P2Rank `NOT FOUND` but packages ok → see below. This only affects the DHCA
  notebook.

## Two setup problems and their fixes

**Vina fails to build.** The AutoDock Vina Python bindings compile from source
and need SWIG and the Boost headers present first. Without them pip aborts at
metadata generation, and because pip resolves the whole batch before installing
anything, *one failure prevents every other package from installing*. Run this
before the install cell:

```python
!apt-get install -y swig libboost-all-dev
```

**The P2Rank URL 404s.** The release asset uses an underscore, not a hyphen:

```
p2rank_2.4.tar.gz      correct
p2rank-2.4.tar.gz      404
```

## Known issue: P2Rank failures are silent

The install cell wraps the P2Rank download in `except: pass`. If the download
fails — network interruption, GitHub rate limit, a moved release URL — the cell
still prints `Installed.` and gives no indication anything went wrong. The
failure only surfaces much later, in the pocket-detection stage, as an unrelated
looking error.

If the check above reports `p2rank: NOT FOUND`, download it manually:

```python
import urllib.request, tarfile, glob, os
urllib.request.urlretrieve(
    "https://github.com/rdk/p2rank/releases/download/2.4/p2rank-2.4.tar.gz",
    "p2rank.tar.gz")
with tarfile.open("p2rank.tar.gz", "r:gz") as tar:
    tar.extractall()
for f in glob.glob("p2rank*/prank"):
    os.chmod(f, 0o755)
print("p2rank:", glob.glob("p2rank*/prank"))
```

This is the same code as in the install cell, without the exception handler, so
any failure will be reported.

## Runtime

Docking is the slow part. Expect roughly 30–90 minutes per pipeline on a
standard Colab CPU runtime, depending on library size and how busy Colab is.
Neither notebook requires a GPU.

Keep the browser tab open. Colab disconnects idle sessions and an interrupted
docking run has to restart from the beginning of that stage.

## Reproducibility

All random seeds are fixed at 42 — docking, Random Forest, MLP, K-means, PCA,
UMAP and conformer embedding. Every tunable parameter is in the `CONFIG`
dictionary at the top of each notebook.

Two things are **not** pinned and will vary between runs:

- **Package versions.** The install cell fetches the latest from PyPI. See
  `requirements.txt` for the versions used to produce the published results.
- **ChEMBL content.** The HPLA notebook downloads its QSAR training data live,
  and ChEMBL grows between releases. See `data/README.md` for the release used.
