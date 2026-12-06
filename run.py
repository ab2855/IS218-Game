import argparse
from panictype import create_app

app = create_app()
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run Panictype locally.")
    parser.add_argument("--host", default="127.0.0.1", help="Default: this computer only. Use 0.0.0.0 for a trusted local Wi-Fi phone demo.")
    args = parser.parse_args()
    print("PanicType: open http://127.0.0.1:4190 on this computer")
    app.run(host=args.host, port=4190, debug=False)
