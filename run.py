from app import create_app

app = create_app("development")

if __name__ == "__main__":
    # Dev server — single-threaded, fine for local testing
    app.run(host="0.0.0.0", port=5000, debug=True)