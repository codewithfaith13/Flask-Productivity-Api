from faker import Faker

from config import app, db
from models import User, Note

fake = Faker()
categories = ["General", "Work", "Personal", "Ideas", "Study"]

with app.app_context():
    print("Clearing old data...")
    Note.query.delete()
    User.query.delete()

    print("Creating users and notes...")
    for name in ["faith", "rose", "amina"]:
        user = User(username=name)
        user.password_hash = "password123"
        db.session.add(user)
        db.session.commit()

        # 12 notes each so pagination has more than one page
        for i in range(12):
            note = Note(
                title=fake.sentence(nb_words=4),
                content=fake.paragraph(nb_sentences=3),
                category=categories[i % len(categories)],
                user_id=user.id,
            )
            db.session.add(note)
        db.session.commit()

    print("Done! Log in with faith / password123")
