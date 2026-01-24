from dotenv import load_dotenv
load_dotenv()

from flask import Flask
from src.api.routes import api_routes

app = Flask(__name__)
app.register_blueprint(api_routes)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
