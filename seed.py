from faker import Faker
from app import app
from config import db
from models import Entry, User

fake = Faker("en_KE")
seed_password = "Taskforce_141"

def seed():
    Entry.query.delete()
    User.query.delete()
    db.session.commit()

    user = User(username="user1")
    user.password_hash = seed_password
    db.session.add(user)
    db.session.commit()

    entries = []
    for _ in range(5):
        entries.append(
            Entry(
                title=fake.sentence(nb_words=4).rstrip("."),
                content=fake.paragraph(nb_sentences=3),
                user_id=user.id,
            )
        )
    db.session.add_all(entries)
    db.session.commit()
    print(f"Seeded 1 user and {len(entries)} entries.")
    print(f"Log in as user1 with password '{seed_password}'.")

if __name__ == "__main__":
    with app.app_context():
        seed()