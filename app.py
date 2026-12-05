from flask import Flask, render_template, request, redirect, abort
from markupsafe import Markup
import json
import os
import markdown

app = Flask(__name__)
FILE = "notes.json"


def load_notes():
    if not os.path.exists(FILE):
        return []
    try:
        with open(FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return []


def save_notes(notes):
    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(notes, f, indent=4, ensure_ascii=False)


def find_note(notes, note_id):
    return next((n for n in notes if n["id"] == note_id), None)


@app.route("/")
def home():
    return render_template("index.html", notes=load_notes())


@app.route("/add", methods=["POST"])
def add_note():
    title = request.form.get("title", "").strip()
    content = request.form.get("content", "").strip()
    if title:
        notes = load_notes()
        new_id = max((n["id"] for n in notes), default=0) + 1
        notes.append({"id": new_id, "title": title, "content": content})
        save_notes(notes)
    return redirect("/")


@app.route("/delete/<int:note_id>")
def delete_note(note_id):
    notes = [n for n in load_notes() if n["id"] != note_id]
    save_notes(notes)
    return redirect("/")


@app.route("/edit/<int:note_id>", methods=["GET", "POST"])
def edit_note(note_id):
    notes = load_notes()
    note = find_note(notes, note_id)
    if note is None:
        abort(404)
    if request.method == "POST":
        note["title"] = request.form.get("title", note["title"]).strip()
        note["content"] = request.form.get("content", note["content"]).strip()
        save_notes(notes)
        return redirect("/")
    return render_template("index.html", notes=notes, edit_note=note)


@app.route("/preview/<int:note_id>")
def preview(note_id):
    notes = load_notes()
    note = find_note(notes, note_id)
    if note is None:
        abort(404)
    html = Markup(markdown.markdown(note["content"]))
    return render_template("index.html", notes=notes, preview=html, preview_title=note["title"])


if __name__ == "__main__":
    app.run()