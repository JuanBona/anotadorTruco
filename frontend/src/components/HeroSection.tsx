"use client";

import React from "react";
import { motion } from "framer-motion";

const HeroSection: React.FC = () => {
  return (
    <motion.section
      initial={{ opacity: 0, y: 24 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.8, ease: [0.25, 0.1, 0.25, 1] }}
      className="relative px-8 py-16 md:py-24 lg:py-32"
    >
      {/* Content Container */}
      <div className="max-w-4xl mx-auto text-center">
        {/* Title with Apple-style typography */}
        <motion.h1
          initial={{ opacity: 0, y: 24 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.1, ease: [0.25, 0.1, 0.25, 1] }}
          className="text-4xl md:text-5xl lg:text-6xl font-semibold tracking-tight text-[#1D1D1F] mb-6"
          style={{ lineHeight: '1.08' }}
        >
          El Truco
          <span className="block text-[#86868B] font-normal mt-2">
            Más que un juego, un ritual.
          </span>
        </motion.h1>

        {/* Subtitle with generous line-height */}
        <motion.p
          initial={{ opacity: 0, y: 24 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.2, ease: [0.25, 0.1, 0.25, 1] }}
          className="text-lg md:text-xl text-[#6E6E73] max-w-2xl mx-auto leading-relaxed"
          style={{ lineHeight: '1.6' }}
        >
          Nacido en los pasillos de la UTN Rosario, este proyecto transforma la pasión del truco
          en una experiencia digital precisa. Cada envido y cada flor se registran con la seriedad
          de la mesa, pero con la eficiencia que solo la tecnología puede ofrecer.
        </motion.p>

        {/* CTA Buttons */}
        <motion.div
          initial={{ opacity: 0, y: 24 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.3, ease: [0.25, 0.1, 0.25, 1] }}
          className="flex flex-col sm:flex-row gap-4 justify-center mt-10"
        >
          <button className="btn-primary text-base">
            Nueva Partida
          </button>
          <button className="btn-secondary text-base">
            Ver Torneos
          </button>
        </motion.div>
      </div>
    </motion.section>
  );
};

export default HeroSection;