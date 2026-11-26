import React from 'react';
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, Cell, ReferenceLine } from 'recharts';
import { FeatureContribution } from '../types';

interface WaterfallChartProps {
  features: FeatureContribution[];
  title?: string;
  metricLabel?: string;
}

export const WaterfallChart: React.FC<WaterfallChartProps> = ({
  features,
  title = "Patient Feature Attributions (XAI)",
  metricLabel = "Attribution Impact"
}) => {
  // Format data for Recharts
  const data = features.slice(0, 8).map(f => ({
    name: f.feature,
    value: Math.round(f.contribution * 1000) / 1000,
    direction: f.direction,
    meaning: f.clinical_meaning
  }));

  return (
    <div className="bg-white rounded-2xl border border-slate-200/80 p-5 shadow-sm">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h4 className="text-sm font-bold text-slate-800">{title}</h4>
          <p className="text-xs text-slate-400">Green = protective factor | Red = elevates risk probability</p>
        </div>
        <span className="text-[11px] px-2.5 py-1 rounded bg-slate-100 text-slate-600 font-medium">Glass-Box XAI</span>
      </div>

      <div className="h-64 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data} layout="vertical" margin={{ top: 5, right: 30, left: 140, bottom: 5 }}>
            <XAxis type="number" tick={{ fontSize: 11, fill: '#64748b' }} />
            <YAxis
              type="category"
              dataKey="name"
              tick={{ fontSize: 11, fill: '#334155' }}
              width={130}
            />
            <Tooltip
              content={({ active, payload }) => {
                if (active && payload && payload.length) {
                  const d = payload[0].payload;
                  return (
                    <div className="bg-slate-900 text-white p-3 rounded-xl text-xs max-w-xs shadow-xl">
                      <p className="font-bold text-sky-300">{d.name}</p>
                      <p className="mt-1 font-semibold">{metricLabel}: <span className={d.value > 0 ? "text-rose-400" : "text-emerald-400"}>{d.value > 0 ? `+${d.value}` : d.value}</span></p>
                      <p className="mt-1 text-slate-300 text-[11px]">{d.meaning}</p>
                    </div>
                  );
                }
                return null;
              }}
            />
            <ReferenceLine x={0} stroke="#94a3b8" strokeDasharray="3 3" />
            <Bar dataKey="value" radius={[0, 4, 4, 0]}>
              {data.map((entry, index) => (
                <Cell
                  key={`cell-${index}`}
                  fill={entry.value > 0 ? '#f43f5e' : '#10b981'}
                />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};
