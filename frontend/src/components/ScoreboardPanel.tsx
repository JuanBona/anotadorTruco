"use client";

import React, { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { useMatchScore } from "../hooks/useMatchScore";
import { TeamEnum } from "../types";

interface ScoreboardPanelProps {
  matchId: number;
}

const ScoreboardPanel: React.FC<ScoreboardPanelProps> = ({ matchId }) => {
  const { scoreNosotros, scoreEllos, loading, error, addPoints } = useMatchScore(matchId);
  const [hoveredPanel, setHoveredPanel] = useState<TeamEnum | null>(null);

  if (loading) {
    return (
      <div className="glass-card p-12 text-center">
        <div className="text-[#86868B] font-light">Cargando partida...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="glass-card p-12 text-center">
        <div className="text-[#FF3B30] font-light">Error: {error}</div>
      </div>
    );
  }

  const scorePopVariants = {
    initial: { y: 0, opacity: 1 },
    animate: {
      y: [-4, 4, 0],
      opacity: [0.7, 1, 1],
      scale: [1, 1.08, 1],
      transition: { type: "spring", stiffness: 400, damping: 15 }
    },
  };

  const buttonVariants = {
    hidden: { opacity: 0, scale: 0.7, y: 8 },
    visible: {
      opacity: 1,
      scale: 1,
      y: 0,
      transition: { duration: 0.25, ease: [0.25, 0.1, 0.25, 1] }
    },
  };

  const handleAddPoints = (team: TeamEnum, points: number) => {
    addPoints(team, points);
  };

  return (
    <motion.div
      layout
      className="glass-card-elevated p-8 md:p-12 max-w-lg mx-auto"
    >
      {/* Header */}
      <div className="text-center mb-8">
        <h3 className="text-sm font-medium text-[#86868B] uppercase tracking-wide mb-1">
          Partida en curso
        </h3>
        <h2 className="text-2xl font-semibold tracking-tight text-[#1D1D1F]">
          El Anotador
        </h2>
      </div>

      {/* Score Grid */}
      <div className="flex gap-6">
        {/* Panel Nosotros */}
        <motion.div
          className="flex-1 flex flex-col items-center justify-center p-8 rounded-3xl
                     bg-white/50 backdrop-blur-md border border-white/30
                     transition-all duration-300 ease-in-out"
          onMouseEnter={() => setHoveredPanel(TeamEnum.NOSOTROS)}
          onMouseLeave={() => setHoveredPanel(null)}
          whileHover={{ scale: 1.02 }}
        >
          <span className="text-sm font-medium text-[#86868B] uppercase tracking-wide mb-4">
            Nosotros
          </span>

          <AnimatePresence mode="wait">
            <motion.span
              key={scoreNosotros}
              variants={scorePopVariants}
              initial="initial"
              animate="animate"
              className="text-6xl md:text-7xl font-semibold tracking-tight text-[#1D1D1F]"
              style={{ fontVariantNumeric: 'tabular-nums' }}
            >
              {scoreNosotros}
            </motion.span>
          </AnimatePresence>

          <motion.div
            className="flex gap-3 mt-6"
            variants={buttonVariants}
            initial="hidden"
            animate={hoveredPanel === TeamEnum.NOSOTROS ? "visible" : "hidden"}
          >
            <motion.button
              whileTap={{ scale: 0.9 }}
              className="btn-icon bg-[#0071E3] text-white text-lg font-medium
                         hover:bg-[#0077ED] shadow-apple-sm"
              onClick={() => handleAddPoints(TeamEnum.NOSOTROS, 1)}
            >
              +1
            </motion.button>
            <motion.button
              whileTap={{ scale: 0.9 }}
              className="btn-icon bg-[#FF3B30]/10 text-[#FF3B30] text-lg font-medium
                         hover:bg-[#FF3B30]/20"
              onClick={() => handleAddPoints(TeamEnum.NOSOTROS, -1)}
            >
              −1
            </motion.button>
          </motion.div>
        </motion.div>

        {/* Divider */}
        <div className="flex flex-col items-center justify-center">
          <div className="w-px h-full bg-gradient-to-b from-transparent via-gray-200 to-transparent" />
        </div>

        {/* Panel Ellos */}
        <motion.div
          className="flex-1 flex flex-col items-center justify-center p-8 rounded-3xl
                     bg-white/50 backdrop-blur-md border border-white/30
                     transition-all duration-300 ease-in-out"
          onMouseEnter={() => setHoveredPanel(TeamEnum.ELLOS)}
          onMouseLeave={() => setHoveredPanel(null)}
          whileHover={{ scale: 1.02 }}
        >
          <span className="text-sm font-medium text-[#86868B] uppercase tracking-wide mb-4">
            Ellos
          </span>

          <AnimatePresence mode="wait">
            <motion.span
              key={scoreEllos}
              variants={scorePopVariants}
              initial="initial"
              animate="animate"
              className="text-6xl md:text-7xl font-semibold tracking-tight text-[#1D1D1F]"
              style={{ fontVariantNumeric: 'tabular-nums' }}
            >
              {scoreEllos}
            </motion.span>
          </AnimatePresence>

          <motion.div
            className="flex gap-3 mt-6"
            variants={buttonVariants}
            initial="hidden"
            animate={hoveredPanel === TeamEnum.ELLOS ? "visible" : "hidden"}
          >
            <motion.button
              whileTap={{ scale: 0.9 }}
              className="btn-icon bg-[#0071E3] text-white text-lg font-medium
                         hover:bg-[#0077ED] shadow-apple-sm"
              onClick={() => handleAddPoints(TeamEnum.ELLOS, 1)}
            >
              +1
            </motion.button>
            <motion.button
              whileTap={{ scale: 0.9 }}
              className="btn-icon bg-[#FF3B30]/10 text-[#FF3B30] text-lg font-medium
                         hover:bg-[#FF3B30]/20"
              onClick={() => handleAddPoints(TeamEnum.ELLOS, -1)}
            >
              −1
            </motion.button>
          </motion.div>
        </motion.div>
      </div>

      {/* Target Score */}
      <div className="text-center mt-8 pt-6 border-t border-gray-200/50">
        <span className="text-sm text-[#86868B]">
          Primero a <span className="font-medium text-[#1D1D1F]">30 puntos</span>
        </span>
      </div>
    </motion.div>
  );
};

export default ScoreboardPanel;