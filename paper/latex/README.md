# The paper as LaTeX

`main.pdf` is the working draft of 18 December 2026, built from `main.tex`. It records the study as it stood that day, and it is not peer reviewed. The other draft in `paper/paper.md` is the template the version 3 analysis fills once the main run lands.

Every figure in `figures/` and every table in `generated/` is built from the committed aggregates in `results/` by `build.py`, so a new results file changes the paper by rebuilding, never by retyping. The numbers in the prose were checked by hand against those files on 18 December, so read them again after any new run.

## Rebuild

From the repository root, with the plots environment from [the setup guide](../../docs/setup-new-machine.md) and Tectonic, a small LaTeX engine.

```sh
../../work/plots/bin/python paper/latex/build.py
tectonic paper/latex/main.tex
```

Tectonic fetches the LaTeX packages it needs on first use. Without it, upload this folder to Overleaf and compile `main.tex` with pdfLaTeX or XeLaTeX.
