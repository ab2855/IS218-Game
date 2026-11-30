from panictype import create_app

app = create_app()
if __name__ == "__main__":
    print("PanicType: open http://127.0.0.1:4190")
    app.run(host="127.0.0.1", port=4190, debug=False)
