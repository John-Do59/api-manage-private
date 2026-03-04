from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.schemas.formation import FormationCreate, FormationUpdate, FormationResponse
from app.schemas.pagination import PaginatedResponse
from app.services.formation import FormationService
from app.utils.pagination import get_pagination_params, to_paginated_response

router = APIRouter(prefix="/formations", tags=["Formations"])


@router.post("/", response_model=FormationResponse, status_code=status.HTTP_201_CREATED)
def create_formation_route(formation: FormationCreate, db: Session = Depends(get_db)):
    return FormationService.create(db, formation)


@router.get("/", response_model=PaginatedResponse[FormationResponse])
def get_formations_route(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    skip, limit = get_pagination_params(page, size)
    items = FormationService.list(db, skip=skip, limit=limit)
    total = FormationService.get_total(db)
    return to_paginated_response(items, total, page, size)


@router.get("/{formation_id}", response_model=FormationResponse)
def get_formation_route(formation_id: int, db: Session = Depends(get_db)):
    return FormationService.get_by_id(db, formation_id)


@router.put("/{formation_id}", response_model=FormationResponse)
def update_formation_route(
    formation_id: int, formation: FormationUpdate, db: Session = Depends(get_db)
):
    return FormationService.update(db, formation_id, formation)


@router.delete("/{formation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_formation_route(formation_id: int, db: Session = Depends(get_db)):
    FormationService.delete(db, formation_id)
    return None
