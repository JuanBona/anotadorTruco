"use client";

import React from "react";
import HeroSection from "../components/HeroSection";
import ScoreboardPanel from "../components/ScoreboardPanel";
import { motion } from "framer-motion";

export default function Home() {
  const exampleMatchId = 1;

  return (
    <div className="min-h-screen bg-[#F5F5F7]">
      {/* Main Content */}
      <main className="relative">
        <HeroSection />

        {/* Dashboard Section */}
        <section className="px-8 py-12 md:py-16">
          <div className="max-w-6xl mx-auto">
            {/* Section Title */}
            <motion.div
              initial={{ opacity: 0, y: 16 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: 0.4 }}
              className="text-center mb-12"
            >
              <h2 className="text-2xl md:text-3xl font-semibold tracking-tight text-[#1D1D1F] mb-3">
                Tu Dashboard
              </h2>
              <p className="text-[#86868B] max-w-md mx-auto">
                Gestiona tus partidas y torneos en un solo lugar
              </p>
            </motion.div>

            {/* Bento Grid */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              {/* Active Tournaments Card */}
              <motion.div
                initial={{ opacity: 0, y: 24 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.6, delay: 0.5 }}
                className="glass-card p-8 flex flex-col min-h-[280px]"
              >
                <div className="flex items-center gap-3 mb-6">
                  <div className="w-10 h-10 rounded-full bg-[#34C759]/10 flex items-center justify-center">
                    <svg className="w-5 h-5 text-[#34C759]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 3v4M3 5h4M6 17v4m-2-2h4m5-16l2.286 6.857L21 12l-5.714 2.143L13 21l-2.286-6.857L5 12l5.714-2.143L13 3z" />
                    </svg>
                  </div>
                  <h3 className="text-lg font-semibold tracking-tight text-[#1D1D1F]">
                    Torneos Activos
                  </h3>
                </div>
                <div className="flex-1 flex items-center justify-center">
                  <p className="text-[#86868B] text-center text-sm">
                    No hay torneos activos
                  </p>
                </div>
                <button className="btn-secondary w-full mt-4 text-sm">
                  Crear Torneo
                </button>
              </motion.div>

              {/* Central Anotador */}
              <motion.div
                initial={{ opacity: 0, y: 24 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.6, delay: 0.6 }}
                className="md:col-span-1 flex items-center justify-center"
              >
                <ScoreboardPanel matchId={exampleMatchId} />
              </motion.div>

              {/* History Card */}
              <motion.div
                initial={{ opacity: 0, y: 24 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.6, delay: 0.7 }}
                className="glass-card p-8 flex flex-col min-h-[280px]"
              >
                <div className="flex items-center gap-3 mb-6">
                  <div className="w-10 h-10 rounded-full bg-[#0071E3]/10 flex items-center justify-center">
                    <svg className="w-5 h-5 text-[#0071E3]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
                    </svg>
                  </div>
                  <h3 className="text-lg font-semibold tracking-tight text-[#1D1D1F]">
                    Historial
                  </h3>
                </div>
                <div className="flex-1 space-y-3">
                  {[
                    { name: "Torneo de Verano", status: "Finalizado", won: true },
                    { name: "Liga UTN 2024", status: "Finalizado", won: false },
                    { name: "Copa Amistad", status: "En curso", won: null },
                  ].map((item, i) => (
                    <div
                      key={i}
                      className="flex items-center justify-between py-3 border-b border-gray-100 last:border-0"
                    >
                      <div>
                        <p className="text-sm font-medium text-[#1D1D1F]">{item.name}</p>
                        <p className="text-xs text-[#86868B]">{item.status}</p>
                      </div>
                      {item.won !== null && (
                        <span className={`text-xs font-medium px-3 py-1 rounded-full ${
                          item.won
                            ? 'bg-[#34C759]/10 text-[#34C759]'
                            : 'bg-[#86868B]/10 text-[#86868B]'
                        }`}>
                          {item.won ? 'Ganado' : '2do'}
                        </span>
                      )}
                    </div>
                  ))}
                </div>
                <button className="btn-secondary w-full mt-4 text-sm">
                  Ver todo el historial
                </button>
              </motion.div>
            </div>
          </div>
        </section>
      </main>
    </div>
  );
}