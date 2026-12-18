"""Build the supplied official-template paper with Tectonic or latexmk."""
from pathlib import Path
import shutil,subprocess
root=Path(__file__).resolve().parents[1];paper=root/'paper'
tectonic=shutil.which('tectonic')
if tectonic:subprocess.run([tectonic,'-X','compile','main.tex','--keep-logs'],cwd=paper,check=True)
elif shutil.which('latexmk'):subprocess.run(['latexmk','-xelatex','-interaction=nonstopmode','main.tex'],cwd=paper,check=True)
else:raise SystemExit('Install Tectonic or a TeX distribution with latexmk. The provided PDF needs no compiler.')
