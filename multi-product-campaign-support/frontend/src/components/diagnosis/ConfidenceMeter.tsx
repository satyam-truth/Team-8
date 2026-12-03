'use client';

interface ConfidenceMeterProps {
  value: number; // 0-100
  size?: 'sm' | 'md' | 'lg' | 'xl';
  showLabel?: boolean;
  label?: string;
}

const sizeConfig = {
  sm: { width: 60, height: 60, strokeWidth: 6, fontSize: 'text-xs' },
  md: { width: 80, height: 80, strokeWidth: 8, fontSize: 'text-sm' },
  lg: { width: 100, height: 100, strokeWidth: 10, fontSize: 'text-base' },
  xl: { width: 140, height: 140, strokeWidth: 12, fontSize: 'text-lg' },
};

function getColor(value: number): string {
  if (value >= 85) return '#22c55e'; // green
  if (value >= 70) return '#f59e0b'; // amber
  if (value >= 50) return '#f97316'; // orange
  return '#ef4444'; // red
}

function getLabel(value: number): string {
  if (value >= 85) return 'High';
  if (value >= 70) return 'Medium';
  if (value >= 50) return 'Low';
  return 'Very Low';
}

export function ConfidenceMeter({ value, size = 'md', showLabel = false, label }: ConfidenceMeterProps) {
  const config = sizeConfig[size];
  const color = getColor(value);
  const circumference = 2 * Math.PI * (config.width / 2 - config.strokeWidth);
  const offset = circumference * (1 - value / 100);

  return (
    <div className="flex flex-col items-center gap-2">
      <div className="relative" style={{ width: config.width, height: config.height }}>
        <svg width={config.width} height={config.height} className="transform -rotate-90">
          {/* Background circle */}
          <circle
            cx={config.width / 2}
            cy={config.height / 2}
            r={config.width / 2 - config.strokeWidth}
            fill="none"
            stroke="#e5e7eb"
            strokeWidth={config.strokeWidth}
          />
          {/* Progress circle */}
          <circle
            cx={config.width / 2}
            cy={config.height / 2}
            r={config.width / 2 - config.strokeWidth}
            fill="none"
            stroke={color}
            strokeWidth={config.strokeWidth}
            strokeLinecap="round"
            strokeDasharray={circumference}
            strokeDashoffset={offset}
            style={{ transition: 'stroke-dashoffset 0.5s ease-out' }}
          />
        </svg>
        <div className="absolute inset-0 flex items-center justify-center">
          <span className={config.fontSize} style={{ color, fontWeight: 600 }}>
            {value}%
          </span>
        </div>
      </div>
      {(showLabel || label) && (
        <div className="text-center">
          {label ? (
            <p className="text-sm text-gray-600">{label}</p>
          ) : (
            <>
              <p className="text-sm font-medium text-gray-900">{getLabel(value)} Confidence</p>
              <p className="text-xs text-gray-500">Threshold for Self Service: 85%</p>
            </>
          )}
        </div>
      )}
    </div>
  );
}