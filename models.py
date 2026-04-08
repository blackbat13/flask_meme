from datetime import datetime
from extensions import db


class Meme(db.Model):
    __tablename__ = "memes"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    filename = db.Column(db.String(300), nullable=False)
    tags = db.Column(db.String(500), nullable=False, default="")
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)

    def tag_list(self):
        """Return tags as a cleaned list of strings."""
        return [t.strip().lower() for t in self.tags.split(",") if t.strip()]

    def __repr__(self):
        return f"<Meme {self.id}: {self.title}>"
