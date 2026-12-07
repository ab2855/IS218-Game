# Public play and server deployment
Guest play: https://ab2855.github.io/IS218-Game/play.html — no installation. Guest results are temporary and do not satisfy the signed-in saved-history demo by themselves.

The Flask account version requires Python server hosting and a persistent volume. Hosting has not yet been connected.
Build: `pip install -r requirements-hosting.txt`
Start: `gunicorn --bind 0.0.0.0:$PORT --workers 1 "panictype:create_app()"`

Configure PANICTYPE_SECRET_KEY as a long stable random hosting secret, PANICTYPE_HTTPS=1, and PANICTYPE_DATABASE as a SQLite filename on a writable persistent mounted directory. The directory must exist. Do not use ephemeral storage for account history. Check any hosting/storage price before creating a paid service.

After deployment, verify sign-up, sign-in, race save, sign-out/sign-in history, second-account isolation, password update and restart persistence over HTTPS. These production checks remain pending.

To refresh the guest site after game changes: install the normal requirements, run `PYTHONPATH=. python scripts/export_guest.py` (PowerShell: set `$env:PYTHONPATH='.'` first), and commit docs/play.html plus docs/play-assets. The public export has no backend requests for guest races.
