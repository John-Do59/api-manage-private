from sqlalchemy.orm import Session
from app.db.database import SessionLocal, engine, Base
from app.models.user import User, Role
from app.models.formation import Formation
from app.models.session import SessionFormation, SessionStatus
from app.models.inscription import Inscription
from datetime import date, timedelta, datetime

def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        # Clear existing data to be idempotent (DANGEROUS but OK for E2E)
        db.query(Inscription).delete()
        db.query(SessionFormation).delete()
        db.query(Formation).delete()
        db.query(User).delete()
        db.commit()

        # Create a Formateur
        formateur = User(
            email="formateur@test.com",
            surname="Test",
            name="Formateur",
            birth_date=datetime(1980, 1, 1),
            role=Role.TEACHER,
            is_active=True
        )
        db.add(formateur)
        
        # Create an Etudiant
        etudiant = User(
            email="student@test.com",
            surname="Test",
            name="Etudiant",
            birth_date=datetime(2000, 1, 1),
            role=Role.STUDENT,
            is_active=True
        )
        db.add(etudiant)
        
        # Create a Formation
        formation = Formation(
            title="Formation Playwright E2E",
            description="Une formation pour tester les E2E",
            duration=35,
            level="débutant"
        )
        db.add(formation)
        db.commit()
        
        # Create a Session
        session = SessionFormation(
            formation_id=formation.id,
            formateur_id=formateur.id,
            date_debut=date.today() + timedelta(days=7),
            date_fin=date.today() + timedelta(days=14),
            capacite_max=10,
            statut=SessionStatus.PLANIFIEE
        )
        db.add(session)
        db.commit()
        
        print(f"Database seeded: 1 Session (ID:{session.id}), 1 Student (ID:{etudiant.id})")
    finally:
        db.close()

if __name__ == "__main__":
    seed()
