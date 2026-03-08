from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base
import enum


class TeamEnum(enum.Enum):
    NOSOTROS = "nosotros"
    ELLOS = "ellos"


class MatchStatus(enum.Enum):
    IN_PROGRESS = "in_progress"
    FINISHED = "finished"
    CANCELLED = "cancelled"


class TournamentStatus(enum.Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    FINISHED = "finished"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relaciones
    matches = relationship("MatchPlayer", back_populates="player")
    tournaments_won = relationship("Tournament", back_populates="winner")


class Match(Base):
    __tablename__ = "matches"

    id = Column(Integer, primary_key=True, index=True)
    score_nosotros = Column(Integer, default=0)
    score_ellos = Column(Integer, default=0)
    winner = Column(String(10), nullable=True)  # 'nosotros' o 'ellos'
    target_score = Column(Integer, default=30)  # 15 o 30 puntos
    status = Column(Enum(MatchStatus), default=MatchStatus.IN_PROGRESS)
    tournament_id = Column(Integer, ForeignKey("tournaments.id"), nullable=True)
    round_number = Column(Integer, nullable=True)  # Ronda del torneo
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    finished_at = Column(DateTime(timezone=True), nullable=True)

    # Relaciones
    players = relationship("MatchPlayer", back_populates="match", cascade="all, delete-orphan")
    hands = relationship("Hand", back_populates="match", cascade="all, delete-orphan")
    tournament = relationship("Tournament", back_populates="matches")


class MatchPlayer(Base):
    """Tabla intermedia para jugadores en cada partida"""
    __tablename__ = "match_players"

    id = Column(Integer, primary_key=True, index=True)
    match_id = Column(Integer, ForeignKey("matches.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    team = Column(Enum(TeamEnum), nullable=False)

    # Relaciones
    match = relationship("Match", back_populates="players")
    player = relationship("User", back_populates="matches")


class Hand(Base):
    """Cada mano/jugada dentro de una partida"""
    __tablename__ = "hands"

    id = Column(Integer, primary_key=True, index=True)
    match_id = Column(Integer, ForeignKey("matches.id"), nullable=False)
    hand_number = Column(Integer, nullable=False)
    envido_nosotros = Column(Integer, default=0)
    envido_ellos = Column(Integer, default=0)
    envido_winner = Column(String(10), nullable=True)
    truco_level = Column(Integer, default=0)  # 0=sin cantar, 1=truco, 2=retruco, 3=vale cuatro
    truco_winner = Column(String(10), nullable=True)
    points_nosotros = Column(Integer, default=0)
    points_ellos = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relaciones
    match = relationship("Match", back_populates="hands")


class Tournament(Base):
    __tablename__ = "tournaments"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    status = Column(Enum(TournamentStatus), default=TournamentStatus.PENDING)
    winner_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    finished_at = Column(DateTime(timezone=True), nullable=True)

    # Relaciones
    matches = relationship("Match", back_populates="tournament")
    brackets = relationship("TournamentBracket", back_populates="tournament", cascade="all, delete-orphan")
    winner = relationship("User", back_populates="tournaments_won")


class TournamentBracket(Base):
    """Estructura del bracket de eliminación directa"""
    __tablename__ = "tournament_brackets"

    id = Column(Integer, primary_key=True, index=True)
    tournament_id = Column(Integer, ForeignKey("tournaments.id"), nullable=False)
    round_number = Column(Integer, nullable=False)  # 1=final, 2=semis, 4=cuartos, 8=octavos
    match_id = Column(Integer, ForeignKey("matches.id"), nullable=True)
    position = Column(Integer, nullable=False)  # Posición en el bracket
    player1_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    player2_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    winner_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    # Relaciones
    tournament = relationship("Tournament", back_populates="brackets")
    match = relationship("Match")