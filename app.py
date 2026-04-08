from flask import Flask
from extensions import db


def create_app():
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///memes.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["UPLOAD_FOLDER"] = "static/uploads"
    app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16 MB limit
    app.config["SECRET_KEY"] = "classroom-meme-app"

    db.init_app(app)

    with app.app_context():
        from models import Meme  # noqa: F401 — register model before create_all
        db.create_all()

    from routes import main
    app.register_blueprint(main)

    return app


if __name__ == "__main__":
    create_app().run(debug=True)
