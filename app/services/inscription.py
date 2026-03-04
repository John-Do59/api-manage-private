from sqlalchemy.orm import Session, joinedload
from sqlalchemy import select, func
from app.models.inscription import Inscription, StatutInscription
from app.models.session import SessionFormation
from app.models.user import User, Role
from app.schemas.inscription import InscriptionCreate, InscriptionUpdate
from app.core.exceptions import NotFoundException, BadRequestException


class InscriptionService:

    @staticmethod
    def create(db: Session, data: InscriptionCreate) -> Inscription:
        # 1. Vérifier si l'apprenant existe
        user = db.get(User, data.user_id)
        if not user:
            raise NotFoundException("Apprenant", data.user_id)

        # 2. Vérifier si c'est bien un apprenant (STUDENT)
        if user.role != Role.STUDENT:
            raise BadRequestException(
                f"L'utilisateur {data.user_id} n'est pas un apprenant."
            )

        # 3. Vérifier si la session existe
        session = db.get(SessionFormation, data.session_id)
        if not session:
            raise NotFoundException("Session", data.session_id)

        # 4. Vérifier si l'apprenant est déjà inscrit
        existing = db.scalar(
            select(Inscription).where(
                Inscription.user_id == data.user_id,
                Inscription.session_id == data.session_id,
            )
        )
        if existing:
            raise BadRequestException("L'apprenant est déjà inscrit à cette session.")

        # 5. Vérifier la capacité pour définir le statut
        nb_actifs = InscriptionService.count_confirmes_by_session(db, data.session_id)

        statut = StatutInscription.CONFIRME.value
        if nb_actifs >= session.capacite_max:
            statut = StatutInscription.EN_ATTENTE.value

        # 6. Créer l'inscription
        inscription = Inscription(**data.model_dump(exclude={"statut"}), statut=statut)
        db.add(inscription)
        db.commit()
        db.refresh(inscription)
        return inscription

    @staticmethod
    def get_by_session(
        db: Session, session_id: int, skip: int = 0, limit: int = 100
    ) -> list[Inscription]:
        # Vérifier si la session existe
        session = db.get(SessionFormation, session_id)
        if not session:
            raise NotFoundException("Session", session_id)

        return db.scalars(
            select(Inscription)
            .options(joinedload(Inscription.user))
            .where(Inscription.session_id == session_id)
            .offset(skip)
            .limit(limit)
        ).all()

    @staticmethod
    def count_by_session(db: Session, session_id: int) -> int:
        return (
            db.scalar(
                select(func.count(Inscription.id)).where(
                    Inscription.session_id == session_id
                )
            )
            or 0
        )

    @staticmethod
    def count_confirmes_by_session(db: Session, session_id: int) -> int:
        return (
            db.scalar(
                select(func.count(Inscription.id)).where(
                    Inscription.session_id == session_id,
                    Inscription.statut == StatutInscription.CONFIRME.value,
                )
            )
            or 0
        )

    @staticmethod
    def get_by_student(
        db: Session, user_id: int, skip: int = 0, limit: int = 100
    ) -> list[Inscription]:
        # Vérifier si l'apprenant existe
        user = db.get(User, user_id)
        if not user:
            raise NotFoundException("Apprenant", user_id)

        return db.scalars(
            select(Inscription)
            .options(
                joinedload(Inscription.session).joinedload(SessionFormation.formation)
            )
            .where(Inscription.user_id == user_id)
            .offset(skip)
            .limit(limit)
        ).all()

    @staticmethod
    def count_by_student(db: Session, user_id: int) -> int:
        return (
            db.scalar(
                select(func.count(Inscription.id)).where(Inscription.user_id == user_id)
            )
            or 0
        )

    @staticmethod
    def delete(db: Session, inscription_id: int) -> None:
        inscription = db.get(Inscription, inscription_id)
        if not inscription:
            raise NotFoundException("Inscription", inscription_id)

        session_id = inscription.session_id
        old_statut = inscription.statut

        db.delete(inscription)
        db.commit()

        # Si on a libéré une place confirmée, on inscrit le premier en attente
        if old_statut == StatutInscription.CONFIRME.value:
            next_in_line = db.scalar(
                select(Inscription)
                .where(
                    Inscription.session_id == session_id,
                    Inscription.statut == StatutInscription.EN_ATTENTE.value,
                )
                .order_by(Inscription.date_inscription.asc())
            )

            if next_in_line:
                next_in_line.statut = StatutInscription.CONFIRME.value
                db.commit()

    @staticmethod
    def update(
        db: Session, inscription_id: int, data: InscriptionUpdate
    ) -> Inscription:
        inscription = db.get(Inscription, inscription_id)
        if not inscription:
            raise NotFoundException("Inscription", inscription_id)

        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(inscription, key, value)

        db.commit()
        db.refresh(inscription)
        return inscription
