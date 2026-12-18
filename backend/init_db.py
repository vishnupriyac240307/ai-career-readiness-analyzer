"""Database initialization and realistic sample dataset seeding script."""

from app import create_app, seed_reference_catalog
from app.extensions import db
from app.seed import seed_demo_data


def init_and_seed(reset: bool = False):
    flask_app = create_app()
    with flask_app.app_context():
        if reset:
            db.drop_all()
            db.create_all()
            seed_reference_catalog()

        if seed_demo_data():
            print("Database initialized and seeded with realistic sample student & admin data.")
        else:
            print("Database already contains users; skipping seed.")


if __name__ == "__main__":
    init_and_seed(reset=True)
