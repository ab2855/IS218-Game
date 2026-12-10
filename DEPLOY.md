# Public guest demo and local account game

Play the free guest demo: https://ab2855.github.io/IS218-Game/play.html

For the presentation, run the full Python account game locally using [README.md](README.md). Paid hosting was declined; unused hosting configuration has been removed. Guest results are temporary. Sign in to the local app for private saved results and account updates.

## Refresh the public guest game
Install requirements.txt, then run:

PowerShell:
```powershell
$env:PYTHONPATH = "."
python scripts/export_guest.py
```

Commit docs/play.html and docs/play-assets after exporting. The exporter reuses the Flask guest template and panictype/static assets. The source assets and exported assets are both required: Python uses one, GitHub Pages uses the other.
