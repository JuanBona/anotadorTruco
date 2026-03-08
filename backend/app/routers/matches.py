from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ..dependencies import get_db
from ..models import Match as MatchModel, MatchPlayer, User, Hand
from ..schemas import (
    MatchCreate, Match as MatchSchema, MatchSummary,
    ScoreUpdate, HandCreate, Hand
)

router = APIRouter(prefix="/matches", tags=["matches"])


@router.post("/", response_model=MatchSchema, status_code=status.HTTP_201_CREATED)
def create_match(match_data: MatchCreate, db: Session = Depends(get_db)):
    """
    Crea una nueva partida de truco.

    - **target_score**: Puntos objetivo (15 o 30)
    - **players**: Lista de jugadores con su equipo asignado
    """
    # Validar que target_score sea 15 o 30
    if match_data.target_score not in [15, 30]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="target_score debe ser 15 o 30"
        )

    # Validar que los usuarios existan
    user_ids = [p.user_id for p in match_data.players]
    users = db.query(User).filter(User.id.in_(user_ids)).all()

    if len(users) != len(user_ids):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Uno o más usuarios no existen"
        )

    # Validar cantidad de jugadores (2 o 4 para truco)
    if len(match_data.players) not in [2, 4]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La partida debe tener 2 o 4 jugadores"
        )

    # Validar que haya jugadores en ambos equipos
    teams = [p.team.value for p in match_data.players]
    if "nosotros" not in teams or "ellos" not in teams:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Debe haber al menos un jugador en cada equipo"
        )

    # Crear la partida
    new_match = MatchModel(
        target_score=match_data.target_score
    )
    db.add(new_match)
    db.flush()  # Para obtener el ID

    # Crear relaciones jugador-partida
    for player_data in match_data.players:
        match_player = MatchPlayer(
            match_id=new_match.id,
            user_id=player_data.user_id,
            team=player_data.team.upper()  # Convertir a mayúsculas para el enum
        )
        db.add(match_player)

    db.commit()
    db.refresh(new_match)

    return new_match