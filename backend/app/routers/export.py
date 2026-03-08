from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from datetime import datetime
import csv
import io
from ..dependencies import get_db
from ..models import Match, Hand, User, MatchPlayer

router = APIRouter(prefix="/export", tags=["export"])


@router.get("/matches/{match_id}/csv")
def export_match_to_csv(match_id: int, db: Session = Depends(get_db)):
    """
    Exporta una partida a CSV para análisis con Pandas.

    Incluye:
    - Información general de la partida
    - Todas las manos con envido y truco
    - Puntos acumulados
    """
    match = db.query(Match).filter(Match.id == match_id).first()

    if not match:
        raise HTTPException(status_code=404, detail="Partida no encontrada")

    # Crear CSV en memoria
    output = io.StringIO()
    writer = csv.writer(output)

    # Headers
    writer.writerow([
        "match_id", "hand_number", "envido_nosotros", "envido_ellos",
        "envido_winner", "truco_level", "truco_winner",
        "points_nosotros", "points_ellos",
        "cumulative_nosotros", "cumulative_ellos",
        "created_at"
    ])

    # Datos de cada mano
    cumulative_nosotros = 0
    cumulative_ellos = 0

    hands = db.query(Hand).filter(Hand.match_id == match_id).order_by(Hand.hand_number).all()

    for hand in hands:
        cumulative_nosotros += hand.points_nosotros
        cumulative_ellos += hand.points_ellos

        writer.writerow([
            match.id,
            hand.hand_number,
            hand.envido_nosotros,
            hand.envido_ellos,
            hand.envido_winner,
            hand.truco_level,
            hand.truco_winner,
            hand.points_nosotros,
            hand.points_ellos,
            cumulative_nosotros,
            cumulative_ellos,
            hand.created_at.isoformat() if hand.created_at else None
        ])

    output.seek(0)

    # Nombre del archivo
    filename = f"truco_match_{match_id}_{datetime.now().strftime('%Y%m%d_%H%M')}.csv"

    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


@router.get("/users/{user_id}/history/csv")
def export_user_history(user_id: int, db: Session = Depends(get_db)):
    """
    Exporta el historial de partidas de un usuario a CSV.

    Útil para análisis personalizado con Pandas.
    """
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    # Obtener todas las partidas del usuario
    match_ids = db.query(MatchPlayer.match_id).filter(
        MatchPlayer.user_id == user_id
    ).all()
    match_ids = [m[0] for m in match_ids]

    matches = db.query(Match).filter(Match.id.in_(match_ids)).order_by(Match.created_at.desc()).all()

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "match_id", "date", "team", "score_nosotros", "score_ellos",
        "result", "total_hands", "total_envido_won", "total_truco_won",
        "target_score", "tournament_id"
    ])

    for match in matches:
        # Determinar equipo del usuario
        player_match = db.query(MatchPlayer).filter(
            MatchPlayer.match_id == match.id,
            MatchPlayer.user_id == user_id
        ).first()

        team = player_match.team.value if player_match else "unknown"

        # Resultado para el usuario
        if match.winner:
            result = "won" if match.winner == team else "lost"
        else:
            result = "in_progress"

        # Contar manos y estadísticas
        hands = db.query(Hand).filter(Hand.match_id == match.id).all()
        total_hands = len(hands)
        envido_won = sum(1 for h in hands if h.envido_winner == team)
        truco_won = sum(1 for h in hands if h.truco_winner == team)

        writer.writerow([
            match.id,
            match.created_at.isoformat() if match.created_at else None,
            team,
            match.score_nosotros,
            match.score_ellos,
            result,
            total_hands,
            envido_won,
            truco_won,
            match.target_score,
            match.tournament_id
        ])

    output.seek(0)

    filename = f"truco_user_{user.username}_history_{datetime.now().strftime('%Y%m%d')}.csv"

    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )