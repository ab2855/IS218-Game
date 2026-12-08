"""Build the public guest-only game from the same Flask template and static assets."""
import hashlib
import re
import shutil
import tempfile
from pathlib import Path
from panictype import create_app

def export_guest():
    root = Path(__file__).resolve().parents[1]
    with tempfile.TemporaryDirectory() as folder:
        app = create_app({"TESTING": True, "SECRET_KEY": "static-export-not-a-server-secret", "DATABASE": str(Path(folder) / "export.sqlite")})
        page = app.test_client().get("/guest").get_data(as_text=True)
    page = page.replace("/static/", "play-assets/")
    page = page.replace("Guest races are temporary. Sign in to save results in private history.", "This online guest version does not save account results. Hosted account access is being prepared.")
    page = re.sub(r'<nav aria-label="Main">.*?</nav>', '<nav aria-label="Main"><a href="https://ab2855.github.io/IS218-Portfolio/" class="portfolio-tab">Portfolio</a><a href="index.html">Game home</a><a href="log.html">Project log</a></nav>', page, flags=re.S)
    page = re.sub(r'<section class="messages">.*?</section>', '<section class="messages"><strong>Online guest practice</strong><p>No download needed. This race stays in your browser and is not saved to an account.</p></section>', page, flags=re.S)
    page = page.replace('href="/"', 'href="index.html"').replace('href="/register"', 'href="index.html#accounts"').replace('href="/login"', 'href="index.html#accounts"').replace('href="/guest"', 'href="play.html"')
    # Content hashes make new visuals load immediately instead of using cached CSS/JS.
    for asset in ("app.css", "race.js"):
        digest = hashlib.sha256((root / "panictype" / "static" / asset).read_bytes()).hexdigest()[:12]
        page = page.replace("play-assets/" + asset + '"', "play-assets/" + asset + "?v=" + digest + '"')
    (root / "docs" / "play.html").write_text(page, encoding="utf-8")
    shutil.copytree(root / "panictype" / "static", root / "docs" / "play-assets", dirs_exist_ok=True)

if __name__ == "__main__":
    export_guest()
