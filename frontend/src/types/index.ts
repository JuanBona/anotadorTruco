export interface User {
  id: number;
  username: string;
  email: string;
}

export enum MatchStatus {
  IN_PROGRESS = "in_progress",
  FINISHED = "finished",
  CANCELLED = "cancelled",
}

export enum TeamEnum {
  NOSOTROS = "nosotros",
  ELLOS = "ellos",
}

export interface Hand {
  id: number;
  match_id: number;
  points_nosotros: number;
  points_ellos: number;
  team: TeamEnum;
  timestamp: string; // ISO 8601 format
}

export interface Match {
  id: number;
  score_nosotros: number;
  score_ellos: number;
  status: MatchStatus;
  tournament_id?: number;
  players?: User[]; // Simplified, you might want MatchPlayer for full details
  hands?: Hand[];
}

export enum TournamentStatus {
  PENDING = "pending",
  IN_PROGRESS = "in_progress",
  FINISHED = "finished",
}

export interface Tournament {
  id: number;
  name: string;
  status: TournamentStatus;
  winner_id?: number;
  start_date?: string;
  end_date?: string;
  matches?: Match[];
}

export interface ScoreUpdatePayload {
  team: TeamEnum;
  points: number;
}

export interface HandCreatePayload {
  match_id: number;
  team: TeamEnum;
  points_nosotros: number;
  points_ellos: number;
}
