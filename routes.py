import os
from flask import Blueprint, render_template, request, redirect, url_for, flash
from werkzeug.utils import secure_filename
from extensions import db
from models import Meme

main = Blueprint("main", __name__)

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@main.route("/")
def index():
    query = request.args.get("q", "").strip()
    if query:
        # OR logic: match any tag in the search string
        search_tags = [t.strip().lower() for t in query.split(",") if t.strip()]
        filters = [Meme.tags.ilike(f"%{tag}%") for tag in search_tags]
        from sqlalchemy import or_
        memes = Meme.query.filter(or_(*filters)).order_by(Meme.uploaded_at.desc()).all()
    else:
        memes = Meme.query.order_by(Meme.uploaded_at.desc()).all()
    return render_template("index.html", memes=memes, query=query)


@main.route("/add", methods=["GET", "POST"])
def add():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        tags = request.form.get("tags", "").strip()
        file = request.files.get("image")

        # Validation
        if not title:
            flash("Title is required.", "danger")
            return render_template("add.html")
        if not file or file.filename == "":
            flash("Please select an image file.", "danger")
            return render_template("add.html")
        if not allowed_file(file.filename):
            flash("Allowed image types: png, jpg, jpeg, gif, webp.", "danger")
            return render_template("add.html")

        filename = secure_filename(file.filename)
        # Avoid overwriting existing files by prefixing with the meme count
        upload_folder = os.path.join(os.path.dirname(__file__), "static", "uploads")
        os.makedirs(upload_folder, exist_ok=True)
        save_path = os.path.join(upload_folder, filename)
        # If filename already exists, prepend a counter
        counter = 1
        base, ext = os.path.splitext(filename)
        while os.path.exists(save_path):
            filename = f"{base}_{counter}{ext}"
            save_path = os.path.join(upload_folder, filename)
            counter += 1

        file.save(save_path)

        meme = Meme(title=title, filename=filename, tags=tags)
        db.session.add(meme)
        db.session.commit()

        flash(f'Meme "{title}" added!', "success")
        return redirect(url_for("main.index"))

    return render_template("add.html")


@main.route("/delete/<int:meme_id>", methods=["POST"])
def delete(meme_id):
    meme = Meme.query.get_or_404(meme_id)
    # Remove the file from disk
    file_path = os.path.join(os.path.dirname(__file__), "static", "uploads", meme.filename)
    if os.path.exists(file_path):
        os.remove(file_path)
    db.session.delete(meme)
    db.session.commit()
    flash(f'Meme "{meme.title}" deleted.', "info")
    return redirect(url_for("main.index"))
