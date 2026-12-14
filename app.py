from config import app, api
from resources.auth import Signup, Login, Logout, CheckSession
from resources.notes import NoteList, NoteDetail

api.add_resource(Signup, "/signup")
api.add_resource(Login, "/login")
api.add_resource(Logout, "/logout")
api.add_resource(CheckSession, "/check_session")
api.add_resource(NoteList, "/notes")
api.add_resource(NoteDetail, "/notes/<int:note_id>")

if __name__ == "__main__":
    app.run(port=5555, debug=True)
