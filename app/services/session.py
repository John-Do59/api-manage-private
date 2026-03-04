from datetime import date
from typing import Optional, Tuple, List, Dict
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import select, func

from app.models.session import SessionFormation, SessionStatus
from app.models.inscription import Inscription
from app.models.user import User, Role  # ← user.py
from app.schemas.session import SessionCreate, SessionUpdate
from app.core.exceptions import NotFoundException, BadRequestException


class SessionService:

    # ── LISTER ──
    @staticmethod
    def list(
        db: Session,
        page: int = 1,
        size: int = 20,
        formation_id: Optional[int] = None,
        formateur_id: Optional[int] = None,
    ) -> Tuple[List[Dict], int]:
        # Sous-requête pour compter les inscrits confirmés par session
        # On ne compte que les inscriptions avec statut 'confirmé'
        confirmed_counts = (
            select(
                Inscription.session_id, 
                func.count(Inscription.id).label("count")
            )
            .where(Inscription.statut == "confirmé")
            .group_by(Inscription.session_id)
            .subquery()
        )

        query = (
            select(
                SessionFormation,
                func.coalesce(confirmed_counts.c.count, 0).label("nombre_inscrits")
            )
            .outerjoin(confirmed_counts, SessionFormation.id == confirmed_counts.c.session_id)
        )

        if formation_id:
            query = query.where(SessionFormation.formation_id == formation_id)
        if formateur_id:
            query = query.where(SessionFormation.formateur_id == formateur_id)

        # Count total for pagination
        total = db.scalar(select(func.count()).select_from(query.subquery()))

        offset = (page - 1) * size
        results = (
            db.execute(
                query.options(
                    joinedload(SessionFormation.formation),
                    joinedload(SessionFormation.formateur),
                    joinedload(SessionFormation.co_formateur),
                )
                .offset(offset)
                .limit(size)
            )
            .all()
        )

        # Formater les résultats pour le contrôleur
        formatted_results = []
        for row in results:
            formatted_results.append({
                "session": row[0],
                "nombre_inscrits": row[1]
            })

        return formatted_results, total

    # ── OBTENIR PAR ID ──
    @staticmethod
    def get_by_id(db: Session, session_id: int) -> SessionFormation:

        session = db.scalar(
            select(SessionFormation)
            .options(
                joinedload(SessionFormation.formation),
                joinedload(SessionFormation.formateur),
                joinedload(SessionFormation.co_formateur),
            )
            .where(SessionFormation.id == session_id)
        )

        if not session:
            raise NotFoundException("Session", session_id)

        return session

    # ── CRÉER ──
    @staticmethod
    def create(db: Session, data: SessionCreate) -> SessionFormation:

        # Vérifier que le formateur existe
        formateur = db.get(User, data.formateur_id)
        if not formateur:
            raise NotFoundException("Formateur", data.formateur_id)

        # Vérifier que c'est bien un formateur
        # Vérifier que c'est bien un formateur
        if formateur.role != Role.TEACHER:
            raise BadRequestException(
                f"L'utilisateur {data.formateur_id} n'a pas le rôle formateur"
            )

        # Vérifier que la formation existe
        from app.services.formation import FormationService

        FormationService.get_by_id(db, data.formation_id)

        # Valider la cohérence métier
        SessionService._validate_session(
            db, data.date_debut, data.date_fin, data.capacite_max, statut=data.statut
        )

        # Créer
        session = SessionFormation(**data.model_dump())
        db.add(session)
        db.commit()
        db.refresh(session)
        return session

    # ── MODIFIER ──
    @staticmethod
    def update(db: Session, session_id: int, data: SessionUpdate) -> SessionFormation:

        session = SessionService.get_by_id(db, session_id)

        # Valider formateur si modifié
        if data.formateur_id is not None:
            formateur = db.get(User, data.formateur_id)
            if not formateur:
                raise NotFoundException("Formateur", data.formateur_id)
            if formateur.role != Role.TEACHER:
                raise BadRequestException(
                    f"L'utilisateur {data.formateur_id} n'a pas le rôle formateur"
                )

        # Valider co-formateur si fourni
        if data.co_formateur_id is not None:
            co_formateur = db.get(User, data.co_formateur_id)
            if not co_formateur:
                raise NotFoundException("Co-Formateur", data.co_formateur_id)
            if co_formateur.role != Role.TEACHER:
                raise BadRequestException(
                    f"Le co-formateur {data.co_formateur_id} n'a pas le rôle formateur"
                )

        # Valider formation si modifiée
        if data.formation_id is not None:
            from app.services.formation import FormationService

            FormationService.get_by_id(db, data.formation_id)

        update_data = data.model_dump(exclude_unset=True)

        # Valider la cohérence métier (dates et capacité)
        new_debut = update_data.get("date_debut", session.date_debut)
        new_fin = update_data.get("date_fin", session.date_fin)
        new_capacite = update_data.get("capacite_max", session.capacite_max)

        new_statut = update_data.get("statut", session.statut)

        SessionService._validate_session(
            db, new_debut, new_fin, new_capacite, session_id, statut=new_statut
        )

        # Appliquer
        for key, value in update_data.items():
            setattr(session, key, value)

        db.commit()
        db.refresh(session)
        return session

    # ── SUPPRIMER ──
    @staticmethod
    def delete(db: Session, session_id: int) -> None:
        session = SessionService.get_by_id(db, session_id)
        db.delete(session)
        db.commit()

    # ── COMPTER INSCRITS ──
    @staticmethod
    def count_inscrits(db: Session, session_id: int) -> int:
        from app.services.inscription import InscriptionService

        return InscriptionService.count_confirmes_by_session(db, session_id)

    @staticmethod
    def _validate_session(
        db: Session,
        date_debut: date,
        date_fin: date,
        capacite_max: int,
        session_id: Optional[int] = None,
        statut: Optional[SessionStatus] = None,
    ) -> None:
        """
        Regroupe les règles de cohérence qui ne peuvent pas être
        vérifiées par le schéma Pydantic seul (ou pour garantir la sécurité du service).
        """

        # 1. Cohérence des dates
        if date_fin <= date_debut:
            raise BadRequestException(
                "La date de fin doit être postérieure à la date de début"
            )

        # 2. Règle de capacité stricte à 13
        if capacite_max != 13:
            raise BadRequestException(
                "La capacité d'une session doit être exactement de 13."
            )

        # 3. Cohérence statut vs inscriptions vs formateurs
        if statut == SessionStatus.EN_COURS:
            nb_inscrits = (
                SessionService.count_inscrits(db, session_id) if session_id else 0
            )
            # Doit être plein (13/13)
            if nb_inscrits < 13:
                raise BadRequestException(
                    f"Une session ne peut pas être 'En cours' si elle n'est pas complète (13/13). "
                    f"Actuellement : {nb_inscrits} inscrits."
                )

            # Doit avoir deux formateurs
            session = db.get(SessionFormation, session_id) if session_id else None
            # On vérifie les IDs dans les données reçues ou l'objet existant
            fid = getattr(session, "formateur_id", None) if session else None
            cid = getattr(session, "co_formateur_id", None) if session else None

            if not fid and not cid:
                # Si on est en création (session est None), on se base sur les arguments (si on les avait)
                # Mais _validate_session est interne. On simplifie la vérification pour l'update.
                pass

            # Dans le cas d'un update, on peut avoir les infos
            if session:
                if not session.formateur_id or not session.co_formateur_id:
                    raise BadRequestException(
                        "Une session 'En cours' doit avoir un formateur et un co-formateur enregistrés."
                    )
