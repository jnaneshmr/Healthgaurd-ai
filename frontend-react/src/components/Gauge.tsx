import React from 'react';

interface GaugeProps {
  score: number; // 0 to 1
  percent: number; // 0 to 100
  label: 'Low Risk' | 'Moderate Risk' | 'High Risk';
  title?: string;
}

export const Gauge: React.FC<GaugeProps> = ({ score, percent, label, title = "Predicted Risk Score" }) => {
  // Angle for 180 degree semi-circle
  const angle = Math.min(180, Math.max(0, score * 180));
  
  // Color configuration
  const getColor = () => {
    if (label === 'Low Risk') return { text: 'text-emerald-600', bg: 'bg-emerald-50', border: 'border-emerald-200', stroke: '#10b981' };
    if (label === 'Moderate Risk') return { text: 'text-amber-600', bg: 'bg-amber-50', border: 'border-amber-200', stroke: '#f59e0b' };
    return { text: 'text-rose-600', bg: 'bg-rose-50', border: 'border-rose-200', stroke: '#f43f5e' };
  };

  const style = getColor();

  return (
    <div className="flex flex-col items-center justify-center p-6 bg-white rounded-2xl border border-slate-200/80 shadow-sm">
      <span className="text-xs font-semibold uppercase tracking-wider text-slate-400 mb-2">{title}</span>
      
      {/* SVG Semi-Circle Speedometer */}
      <div className="relative w-48 h-28 flex items-end justify-center overflow-hidden">
        <svg viewBox="0 0 200 110" className="w-48 h-28">
          {/* Background Track */}
          <path
            d="M 20 100 A 80 80 0 0 1 180 100"
            fill="none"
            stroke="#e2e8f0"
            strokeWidth="18"
            strokeLinecap="round"
          />
          {/* Animated Gauge Arc */}
          <path
            d="M 20 100 A 80 80 0 0 1 180 100"
            fill="none"
            stroke={style.stroke}
            strokeWidth="18"
            strokeDasharray="251.2"
            strokeDashoffset={251.2 - (251.2 * score)}
            strokeLinecap="round"
            className="transition-all duration-1000 ease-out"
          />
        </svg>

        {/* Center Percentage Display */}
        <div className="absolute bottom-1 flex flex-col items-center">
          <span className="text-3xl font-extrabold text-slate-900 tracking-tight">{percent}%</span>
          <span className="text-[11px] text-slate-400 font-medium -mt-0.5">Calibrated Prob</span>
        </div>
      </div>

      {/* Clinical Tier Badge */}
      <div className={`mt-4 px-4 py-1.5 rounded-full border text-xs font-bold uppercase tracking-wider ${style.bg} ${style.border} ${style.text}`}>
        {label}
      </div>
    </div>
  );
};
