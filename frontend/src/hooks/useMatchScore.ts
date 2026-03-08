import { useState, useEffect, useCallback } from "react";
import { getMatch, addHandToMatch } from "../lib/api";
import { TeamEnum } from "../types";

interface UseMatchScoreHook {
  scoreNosotros: number;
  scoreEllos: number;
  loading: boolean;
  error: string | null;
  addPoints: (team: TeamEnum, points: number) => Promise<void>;
  refreshScores: () => Promise<void>;
}

export const useMatchScore = (matchId: number | null): UseMatchScoreHook => {
  const [scoreNosotros, setScoreNosotros] = useState(0);
  const [scoreEllos, setScoreEllos] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchMatchScores = useCallback(async () => {
    if (matchId === null) return;
    setLoading(true);
    setError(null);
    try {
      const match = await getMatch(matchId);
      setScoreNosotros(match.score_nosotros);
      setScoreEllos(match.score_ellos);
    } catch (err) {
      console.error("Failed to fetch match scores:", err);
      setError(err instanceof Error ? err.message : "An unknown error occurred");
    } finally {
      setLoading(false);
    }
  }, [matchId]);

  useEffect(() => {
    fetchMatchScores();
  }, [fetchMatchScores]);

  const addPoints = useCallback(async (team: TeamEnum, points: number) => {
    if (matchId === null) {
      setError("No match ID provided.");
      return;
    }

    setLoading(true);
    setError(null);
    try {
      const payload = {
        match_id: matchId,
        team: team,
        points_nosotros: team === TeamEnum.NOSOTROS ? points : 0,
        points_ellos: team === TeamEnum.ELLOS ? points : 0,
      };

      const newHand = await addHandToMatch(payload);
      console.log("Logged hand for Data Science analysis:", {
        timestamp: newHand.timestamp,
        team: newHand.team,
        value: points,
        matchId: matchId,
      });

      // Optimistically update UI or refetch for consistency
      // For now, let's refetch to ensure consistency with backend
      await fetchMatchScores();
    } catch (err) {
      console.error("Failed to add points:", err);
      setError(err instanceof Error ? err.message : "An unknown error occurred");
      // Revert optimistic update if any
    } finally {
      setLoading(false);
    }
  }, [matchId, fetchMatchScores]);

  return {
    scoreNosotros,
    scoreEllos,
    loading,
    error,
    addPoints,
    refreshScores: fetchMatchScores,
  };
};
