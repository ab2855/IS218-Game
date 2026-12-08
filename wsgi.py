"""Production entry point; serves the same full Flask app as local play."""
from panictype import create_app

app = create_app()
