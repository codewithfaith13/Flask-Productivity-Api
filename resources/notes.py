from flask import request, session
from flask_restful import Resource

from config import db
from models import Note
from resources.auth import login_required


def get_own_note(note_id):
    """Return (note, error). Error is set if the note is missing or belongs to someone else."""
    note = Note.query.get(note_id)
    if not note:
        return None, ({"errors": ["Note not found."]}, 404)
    if note.user_id != session["user_id"]:
        return None, ({"errors": ["Forbidden. This note belongs to another user."]}, 403)
    return note, None


class NoteList(Resource):
    @login_required
    def get(self):
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 5, type=int)
        if page < 1:
            page = 1
        if per_page < 1 or per_page > 50:
            per_page = 5

        # only this user's notes, newest first
        pagination = (
            Note.query.filter_by(user_id=session["user_id"])
            .order_by(Note.created_at.desc(), Note.id.desc())
            .paginate(page=page, per_page=per_page, error_out=False)
        )

        notes = []
        for note in pagination.items:
            notes.append(note.to_dict())

        return {
            "notes": notes,
            "page": pagination.page,
            "per_page": pagination.per_page,
            "total": pagination.total,
            "total_pages": pagination.pages,
        }, 200

    @login_required
    def post(self):
        data = request.get_json() or {}
        title = (data.get("title") or "").strip()
        content = (data.get("content") or "").strip()

        errors = []
        if not title:
            errors.append("Title is required.")
        if not content:
            errors.append("Content is required.")
        if errors:
            return {"errors": errors}, 422

        note = Note(
            title=title,
            content=content,
            category=data.get("category") or "General",
            user_id=session["user_id"],
        )
        db.session.add(note)
        db.session.commit()
        return note.to_dict(), 201


class NoteDetail(Resource):
    @login_required
    def get(self, note_id):
        note, error = get_own_note(note_id)
        if error:
            return error
        return note.to_dict(), 200

    @login_required
    def patch(self, note_id):
        note, error = get_own_note(note_id)
        if error:
            return error

        data = request.get_json() or {}
        for field in ["title", "content", "category"]:
            if field in data:
                value = (data[field] or "").strip()
                if field != "category" and not value:
                    return {"errors": [field.capitalize() + " cannot be empty."]}, 422
                setattr(note, field, value or "General")

        db.session.commit()
        return note.to_dict(), 200

    @login_required
    def delete(self, note_id):
        note, error = get_own_note(note_id)
        if error:
            return error

        db.session.delete(note)
        db.session.commit()
        return "", 204
