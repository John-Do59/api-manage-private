import pytest
from datetime import date, datetime, timedelta
from sqlalchemy import select
from app.models.user import Role, User
from app.models.formation import Formation
from app.models.session import SessionFormation
from app.models.inscription import Inscription, StatutInscription

def setup_session(db):
    formation = Formation(
        title="Waiting List Test",
        description="Description for waiting list testing purpose.",
        duration=35,
        level="avancé",
    )
    db.add(formation)
    teacher = User(
        email="teacher_wl@test.com",
        surname="Doe",
        name="John",
        birth_date=datetime(1980, 1, 1),
        role=Role.TEACHER,
    )
    db.add(teacher)
    db.commit()
    session = SessionFormation(
        formation_id=formation.id,
        formateur_id=teacher.id,
        date_debut=date.today(),
        date_fin=date.today() + timedelta(days=5),
        capacite_max=3, # Small capacity for easy testing
    )
    db.add(session)
    db.commit()
    return session

def test_waiting_list_promotion(client, db):
    session = setup_session(db)
    
    # 1. Inscrire 3 étudiants (doivent être CONFIRME)
    students = []
    for i in range(3):
        s = User(
            email=f"s{i}@test.com",
            surname=f"Surname{i}",
            name=f"Name{i}",
            birth_date=datetime(2000, 1, 1),
            role=Role.STUDENT,
        )
        db.add(s)
        db.commit()
        resp = client.post("/inscriptions/", json={"session_id": session.id, "user_id": s.id})
        assert resp.status_code == 201
        assert resp.json()["statut"] == "confirmé"
        students.append(resp.json())

    # 2. Inscrire un 4ème étudiant (doit être EN_ATTENTE)
    s4 = User(
        email="s4@test.com",
        surname="Surname4",
        name="Name4",
        birth_date=datetime(2000, 1, 1),
        role=Role.STUDENT,
    )
    db.add(s4)
    db.commit()
    resp4 = client.post("/inscriptions/", json={"session_id": session.id, "user_id": s4.id})
    assert resp4.status_code == 201
    assert resp4.json()["statut"] == "en_attente"
    id4 = resp4.json()["id"]

    # 3. Supprimer un des 3 premiers étudiants
    client.delete(f"/inscriptions/{students[0]['id']}")

    # 4. Vérifier que le 4ème est maintenant CONFIRME
    resp_get = client.get(f"/inscriptions/student/{s4.id}")
    # Note: the get_sessions_by_student returns a list in "items"
    assert resp_get.json()["items"][0]["statut"] == "confirmé"

def test_waiting_list_order(client, db):
    session = setup_session(db)
    # Capacité 3.
    # On inscrit 3.
    for i in range(3):
        u = User(email=f"u{i}@test.com", surname=f"User{i}", name=f"Name{i}", birth_date=datetime(2000, 1, 1), role=Role.STUDENT)
        db.add(u)
        db.commit()
        client.post("/inscriptions/", json={"session_id": session.id, "user_id": u.id})

    # On en met 2 en attente
    waiters = []
    for i in range(2):
        u = User(email=f"w{i}@test.com", surname=f"Wait{i}", name=f"Name{i}", birth_date=datetime(2000, 1, 1), role=Role.STUDENT)
        db.add(u)
        db.commit()
        resp = client.post("/inscriptions/", json={"session_id": session.id, "user_id": u.id})
        waiters.append(resp.json())

    # Supprimer un inscrit
    # On a besoin de l'ID d'un des premiers inscrits.
    first_inscription = db.scalar(select(Inscription).where(Inscription.statut == "confirmé").limit(1))
    client.delete(f"/inscriptions/{first_inscription.id}")

    # Le premier waiter (w0) doit être confirmé, le deuxième (w1) toujours en attente
    resp0 = client.get(f"/inscriptions/student/{waiters[0]['user_id']}")
    assert resp0.json()["items"][0]["statut"] == "confirmé"

    resp1 = client.get(f"/inscriptions/student/{waiters[1]['user_id']}")
    assert resp1.json()["items"][0]["statut"] == "en_attente"
