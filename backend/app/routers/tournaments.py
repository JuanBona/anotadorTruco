from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import math
from ..dependencies import get_db
from ..models import Tournament as TournamentModel, TournamentBracket, Match, MatchPlayer, User, TournamentStatus
from ..schemas import TournamentCreate, Tournament as TournamentSchema

router = APIRouter(prefix="/tournaments", tags=["tournaments"])


@router.post("/", response_model=TournamentSchema, status_code=status.HTTP_201_CREATED)
def create_tournament(tournament_data: TournamentCreate, db: Session = Depends(get_db)):
    """
    Crea un torneo y genera el bracket de eliminación directa.

    - **name**: Nombre del torneo
    - **player_ids**: Lista de IDs de jugadores (debe ser potencia de 2)
    """
    # Validar cantidad de jugadores (potencia de 2)
    num_players = len(tournament_data.player_ids)
    if num_players < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Se necesitan al menos 2 jugadores"
        )

    # Verificar que sea potencia de 2
    if not (num_players & (num_players - 1) == 0):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"La cantidad de jugadores debe ser potencia de 2 (2, 4, 8, 16...). Recibido: {num_players}"
        )

    # Verificar que todos los usuarios existan
    users = db.query(User).filter(User.id.in_(tournament_data.player_ids)).all()
    if len(users) != num_players:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Uno o más usuarios no existen"
        )

    # Crear torneo usando el modelo de SQLAlchemy
    tournament = TournamentModel(name=tournament_data.name)
    db.add(tournament)
    db.flush()

    # Generar bracket
    brackets = generate_bracket(db, tournament.id, tournament_data.player_ids)

    tournament.brackets = brackets
    db.commit()
    db.refresh(tournament)

    return tournament


def generate_bracket(db: Session, tournament_id: int, player_ids: List[int]) -> List[TournamentBracket]:
    """
    Genera la estructura del bracket de eliminación directa.

    Ejemplo para 8 jugadores:
    - Ronda 1 (8vos): 4 partidos
    - Ronda 2 (4tos): 2 partidos
    - Ronda 3 (Semis): 1 partido (en truco suele ser al mejor de 3)
    - Ronda 4 (Final): 1 partido
    """
    import random

    num_players = len(player_ids)
    num_rounds = int(math.log2(num_players))

    # Mezclar jugadores aleatoriamente
    shuffled_players = random.sample(player_ids, num_players)

    brackets = []
    position = 0

    # Generar bracket desde la primera ronda hasta la final
    for round_num in range(num_rounds, 0, -1):
        matches_in_round = num_players // (2 ** (num_rounds - round_num + 1))

        for match_idx in range(matches_in_round):
            bracket = TournamentBracket(
                tournament_id=tournament_id,
                round_number=round_num,
                position=position
            )

            # Solo en la primera ronda asignamos jugadores
            if round_num == num_rounds:
                player_idx = match_idx * 2
                if player_idx + 1 < len(shuffled_players):
                    bracket.player1_id = shuffled_players[player_idx]
                    bracket.player2_id = shuffled_players[player_idx + 1]

            brackets.append(bracket)
            position += 1
            db.add(bracket)

    return brackets


@router.get("/", response_model=List[TournamentSchema])
def list_tournaments(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """Lista todos los torneos"""
    return db.query(TournamentModel).order_by(TournamentModel.created_at.desc()).offset(skip).limit(limit).all()


@router.get("/{tournament_id}", response_model=TournamentSchema)
def get_tournament(tournament_id: int, db: Session = Depends(get_db)):
    """Obtiene un torneo con su bracket completo"""
    tournament = db.query(TournamentModel).filter(TournamentModel.id == tournament_id).first()

    if not tournament:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Torneo {tournament_id} no encontrado"
        )

    return tournament


@router.post("/{tournament_id}/start", response_model=TournamentSchema)
def start_tournament(tournament_id: int, db: Session = Depends(get_db)):
    """Inicia el torneo cambiando su estado"""
    tournament = db.query(TournamentModel).filter(TournamentModel.id == tournament_id).first()

    if not tournament:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Torneo {tournament_id} no encontrado"
        )

    if tournament.status != TournamentStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El torneo ya comenzó o finalizó"
        )

    tournament.status = TournamentStatus.IN_PROGRESS
    db.commit()
    db.refresh(tournament)

    return tournament


@router.get("/{tournament_id}/bracket")
def get_tournament_bracket(tournament_id: int, db: Session = Depends(get_db)):
    """Obtiene el bracket del torneo formateado para el frontend"""
    tournament = db.query(TournamentModel).filter(TournamentModel.id == tournament_id).first()

    if not tournament:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Torneo {tournament_id} no encontrado"
        )

    # Organizar brackets por ronda
    rounds = {}
    for bracket in tournament.brackets:
        round_num = bracket.round_number
        if round_num not in rounds:
            rounds[round_num] = []

        round_data = {
            "id": bracket.id,
            "position": bracket.position,
            "player1_id": bracket.player1_id,
            "player2_id": bracket.player2_id,
            "winner_id": bracket.winner_id,
            "match_id": bracket.match_id
        }

        # Agregar nombres de jugadores si existen
        if bracket.player1_id:
            player1 = db.query(User).filter(User.id == bracket.player1_id).first()
            round_data["player1_name"] = player1.username if player1 else None

        if bracket.player2_id:
            player2 = db.query(User).filter(User.id == bracket.player2_id).first()
            round_data["player2_name"] = player2.username if player2 else None

        rounds[round_num].append(round_data)

    return {
        "tournament_id": tournament_id,
        "name": tournament.name,
        "status": tournament.status.value,
        "rounds": rounds
    }