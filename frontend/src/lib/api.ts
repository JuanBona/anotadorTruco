import { Match, HandCreatePayload, Hand, Tournament } from "../types";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";

export const getMatch = async (matchId: number): Promise<Match> => {
  const response = await fetch(`${API_BASE_URL}/matches/${matchId}`);
  if (!response.ok) {
    throw new Error(`Failed to fetch match ${matchId}`);
  }
  return response.json();
};

export const addHandToMatch = async (payload: HandCreatePayload): Promise<Hand> => {
  const response = await fetch(`${API_BASE_URL}/matches/${payload.match_id}/hand`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });
  if (!response.ok) {
    const errorBody = await response.json();
    throw new Error(`Failed to add hand to match ${payload.match_id}: ${errorBody.detail || response.statusText}`);
  }
  return response.json();
};

export const getTournaments = async (): Promise<Tournament[]> => {
  const response = await fetch(`${API_BASE_URL}/tournaments`);
  if (!response.ok) {
    throw new Error("Failed to fetch tournaments");
  }
  return response.json();
};
