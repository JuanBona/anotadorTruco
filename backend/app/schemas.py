from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, List
from enum import Enum


class TeamEnum(str, Enum):
    NOSOTROS = "nosotros"
    ELLOS = "ellos"


class MatchStatus(str, Enum):
    IN_PROGRESS = "in_progress"
    FINISHED = "finished"
    CANCELLED = "cancelled"


# === USER SCHEMAS ===
class UserBase(BaseModel):
    username: str
    email: EmailStr


class UserCreate(UserBase):
    pass


class User(UserBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# === HAND SCHEMAS ===
class HandBase(BaseModel):
    hand_number: int
    envido_nosotros: int = 0
    envido_ellos: int = 0
    envido_winner: Optional[str] = None
    truco_level: int = 0
    truco_winner: Optional[str] = None
    points_nosotros: int = 0
    points_ellos: int = 0


class HandCreate(HandBase):
    match_id: int


class Hand(HandBase):
    id: int
    match_id: int
    created_at: datetime

    class Config:
        from_attributes = True


# === MATCH PLAYER SCHEMAS ===
class MatchPlayerBase(BaseModel):
    user_id: int
    team: TeamEnum


class MatchPlayerCreate(MatchPlayerBase):
    pass


class MatchPlayer(MatchPlayerBase):
    id: int
    match_id: int

    class Config:
        from_attributes = True


# === MATCH SCHEMAS ===
class MatchBase(BaseModel):
    target_score: int = 30  # 15 o 30 puntos


class MatchCreate(MatchBase):
    """Schema para crear una partida"""
    players: List[MatchPlayerCreate]


class MatchUpdate(BaseModel):
    """Schema para actualizar score"""
    score_nosotros: Optional[int] = None
    score_ellos: Optional[int] = None
    winner: Optional[str] = None
    status: Optional[MatchStatus] = None


class Match(MatchBase):
    id: int
    score_nosotros: int
    score_ellos: int
    winner: Optional[str]
    status: MatchStatus
    tournament_id: Optional[int]
    round_number: Optional[int]
    created_at: datetime
    finished_at: Optional[datetime]
    players: List[MatchPlayer] = []
    hands: List[Hand] = []

    class Config:
        from_attributes = True


# === TOURNAMENT SCHEMAS ===
class TournamentBase(BaseModel):
    name: str


class TournamentCreate(TournamentBase):
    player_ids: List[int]  # Lista de IDs de jugadores


class Tournament(TournamentBase):
    id: int
    status: str
    winner_id: Optional[int]
    created_at: datetime
    finished_at: Optional[datetime]

    class Config:
        from_attributes = True


# === RESPONSE SCHEMAS ===
class MatchWithPlayers(Match):
    """Partida con información completa de jugadores"""
    pass


class MatchSummary(BaseModel):
    """Resumen de partida para listados"""
    id: int
    score_nosotros: int
    score_ellos: int
    winner: Optional[str]
    status: MatchStatus
    created_at: datetime
    players_nosotros: List[str] = []
    players_ellos: List[str] = []


class ScoreUpdate(BaseModel):
    """Schema para actualizar puntos"""
    team: TeamEnum
    points: int = 1  # Default 1 punto


class HandCreateWithPoints(BaseModel):
    """Crear mano con cálculo automático de puntos"""
    envido_winner: Optional[str] = None
    envido_points: int = 0
    truco_level: int = 0
    truco_winner: Optional[str] = None