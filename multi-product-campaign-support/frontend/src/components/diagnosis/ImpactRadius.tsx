'use client';

import { Users, Share2, AlertTriangle, Circle } from 'lucide-react';

interface ImpactData {
  directlyAffected: string[];
  potentiallyAffected: string[];
  blastRadiusScore: number;
  description: string;
}

interface ImpactRadiusProps {
  impact: ImpactData;
}

export function ImpactRadius({ impact }: ImpactRadiusProps) {
  const totalAffected = impact.directlyAffected.length + impact.potentiallyAffected.length;
  const score = Math.min(100, impact.blastRadiusScore);

  const getScoreColor = (score: number) => {
    if (score >= 70) return 'text-red-600 bg-red-100';
    if (score >= 40) return 'text-amber-600 bg-amber-100';
    if (score >= 20) return 'text-blue-600 bg-blue-100';
    return 'text-green-600 bg-green-100';
  };

  return (
    <div className="bg-white rounded-xl border border-gray-200 p-6">
      <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
        <AlertTriangle className="w-5 h-5 text-amber-600" />
        Impact Radius
      </h3>

      {/* Score Circle */}
      <div className="flex items-center justify-center gap-8 mb-6">
        <div className="relative" style={{ width: 100, height: 100 }}>
          <svg width={100} height={100} className="transform -rotate-90">
            <circle
              cx={50}
              cy={50}
              r={42}
              fill="none"
              stroke="#e5e7eb"
              strokeWidth={10}
            />
            <circle
              cx={50}
              cy={50}
              r={42}
              fill="none"
              stroke={score >= 70 ? '#ef4444' : score >= 40 ? '#f59e0b' : score >= 20 ? '#3b82f6' : '#22c55e'}
              strokeWidth={10}
              strokeLinecap="round"
              strokeDasharray={2 * Math.PI * 42}
              strokeDashoffset={2 * Math.PI * 42 * (1 - score / 100)}
              style={{ transition: 'stroke-dashoffset 0.5s ease-out' }}
            />
          </svg>
          <div className="absolute inset-0 flex flex-col items-center justify-center">
            <span className="text-2xl font-bold text-gray-900">{Math.round(score)}</span>
            <span className="text-xs text-gray-500">/100</span>
          </div>
        </div>

        <div className="text-left">
          <p className="text-sm text-gray-600">Blast Radius Score</p>
          <p className={`text-lg font-semibold ${getScoreColor(score)}`}>
            {score >= 70 ? 'Critical' : score >= 40 ? 'High' : score >= 20 ? 'Medium' : 'Low'}
          </p>
          <p className="text-sm text-gray-500 mt-2">{impact.description}</p>
        </div>
      </div>

      {/* Affected Campaigns */}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div className="p-4 bg-red-50 border border-red-100 rounded-lg">
          <div className="flex items-center gap-2 mb-3">
            <Circle className="w-5 h-5 text-red-600" />
            <h4 className="font-medium text-gray-900">Directly Affected</h4>
            <span className="px-2 py-0.5 text-xs font-medium bg-red-100 text-red-700 rounded-full">
              {impact.directlyAffected.length}
            </span>
          </div>
          <ul className="space-y-1">
            {impact.directlyAffected.map((campaign) => (
              <li key={campaign} className="text-sm text-gray-700 font-mono">
                {campaign}
              </li>
            ))}
            {impact.directlyAffected.length === 0 && (
              <li className="text-sm text-gray-400">None</li>
            )}
          </ul>
        </div>

        <div className="p-4 bg-amber-50 border border-amber-100 rounded-lg">
          <div className="flex items-center gap-2 mb-3">
            <Share2 className="w-5 h-5 text-amber-600" />
            <h4 className="font-medium text-gray-900">Potentially Affected</h4>
            <span className="px-2 py-0.5 text-xs font-medium bg-amber-100 text-amber-700 rounded-full">
              {impact.potentiallyAffected.length}
            </span>
          </div>
          <ul className="space-y-1">
            {impact.potentiallyAffected.map((campaign) => (
              <li key={campaign} className="text-sm text-gray-700 font-mono">
                {campaign}
              </li>
            ))}
            {impact.potentiallyAffected.length === 0 && (
              <li className="text-sm text-gray-400">None</li>
            )}
          </ul>
        </div>
      </div>

      {/* Legend */}
      <div className="mt-4 pt-4 border-t border-gray-100">
        <p className="text-xs text-gray-500 flex items-center gap-2">
          <span className="w-3 h-3 rounded-full bg-red-500" />
          Direct: Campaigns in the intake request
        </p>
        <p className="text-xs text-gray-500 flex items-center gap-2 mt-1">
          <span className="w-3 h-3 rounded-full bg-amber-500" />
          Potential: Campaigns sharing budgets, targeting, or bid strategies
        </p>
      </div>
    </div>
  );
}