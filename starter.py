from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().with_name(".env"), override=True)

from pkg import create_app


app = create_app()
app.config["TEMPLATES_AUTO_RELOAD"] = True


if __name__ == "__main__":
    app.run(port=8000)
