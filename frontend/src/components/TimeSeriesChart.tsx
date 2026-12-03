"use client";

import React, { useState } from "react";
import { AlertCircle, AlertTriangle, CheckCircle, Info } from "lucide-react";

export interface ReadingPoint {
  timestamp_utc: string;
  value: number | null;
  quality_flag?: string;
}

export interface ChartThresholds {
  unit: string;
  normal_lower?: number | null;
  normal_upper?: number | null;
  warning_lower?: number | null;
  warning_upper?: number | null;
  critical_lower?: number | null;
  critical_upper?: number | null;
}

interface TimeSeriesChartProps {
  title: string;
  data: ReadingPoint[];
  thresholds?: ChartThresholds;
  color?: string;
  height?: number;
}

export const TimeSeriesChart: React.FC<TimeSeriesChartProps> = ({
  title,
  data,
  thresholds,
  color = "#2563EB", // Blue default
  height = 240,
}) => {
  const [hoveredPoint, setHoveredPoint] = useState<ReadingPoint | null>(null);
  const [timeRange, setTimeRange] = useState<"1h" | "4h" | "8h" | "all">("all");

  // Filter based on time range
  let filteredData = data;
  if (timeRange === "1h") {
    filteredData = data.slice(-12); // ~1 hr (5 min intervals)
  } else if (timeRange === "4h") {
    filteredData = data.slice(-48);
  } else if (timeRange === "8h") {
    filteredData = data.slice(-96);
  }

  const validValues = filteredData
    .map((d) => d.value)
    .filter((v): v is number => v !== null && !isNaN(v) && v < 500); // Filter out artificial 999 glitch spikes for scale

  if (validValues.length === 0) {
    return (
      <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm flex flex-col items-center justify-center text-slate-400 h-60">
        <Info className="w-8 h-8 mb-2 stroke-1" />
        <span className="text-sm font-medium">No telemetry readings available in this time range</span>
      </div>
    );
  }

  // Calculate scales
  let minVal = Math.min(...validValues);
  let maxVal = Math.max(...validValues);

  // Expand bounds to include thresholds if defined
  if (thresholds?.warning_upper) maxVal = Math.max(maxVal, thresholds.warning_upper * 1.05);
  if (thresholds?.critical_upper) maxVal = Math.max(maxVal, thresholds.critical_upper * 1.05);
  if (thresholds?.warning_lower) minVal = Math.min(minVal, thresholds.warning_lower * 0.95);
  if (thresholds?.critical_lower) minVal = Math.min(minVal, thresholds.critical_lower * 0.95);

  const range = maxVal - minVal || 1;
  const paddingY = 24;
  const chartHeight = height - paddingY * 2;
  const width = 640;
  const paddingX = 40;
  const chartWidth = width - paddingX * 2;

  const getX = (index: number) => paddingX + (index / Math.max(filteredData.length - 1, 1)) * chartWidth;
  const getY = (val: number | null) => {
    if (val === null || isNaN(val)) return height - paddingY;
    const clamped = Math.max(minVal, Math.min(maxVal, val));
    return height - paddingY - ((clamped - minVal) / range) * chartHeight;
  };

  // Generate SVG path for valid connected points
  let pathD = "";
  filteredData.forEach((d, idx) => {
    if (d.value !== null && !isNaN(d.value) && d.value < 500) {
      const x = getX(idx);
      const y = getY(d.value);
      if (!pathD) {
        pathD = `M ${x} ${y}`;
      } else {
        pathD += ` L ${x} ${y}`;
      }
    }
  });

  const unitStr = thresholds?.unit ? ` (${thresholds.unit})` : "";

  return (
    <div className="bg-white p-4 sm:p-5 rounded-xl border border-slate-200 shadow-sm flex flex-col">
      {/* Header & Range Filters */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-3 border-b border-slate-100 gap-2">
        <div>
          <h4 className="text-sm font-semibold text-slate-800">
            {title} <span className="text-xs font-normal text-slate-500">{unitStr}</span>
          </h4>
          {hoveredPoint ? (
            <div className="text-xs text-slate-600 mt-0.5 flex items-center gap-2">
              <span className="font-mono font-bold text-slate-900">
                {hoveredPoint.value !== null ? hoveredPoint.value.toFixed(2) : "MISSING"} {thresholds?.unit}
              </span>
              <span className="text-slate-400">@ {hoveredPoint.timestamp_utc.slice(11, 19)} UTC</span>
              {hoveredPoint.quality_flag && hoveredPoint.quality_flag !== "GOOD" && (
                <span className="text-[10px] px-1.5 py-0.5 bg-amber-100 text-amber-800 rounded font-medium">
                  {hoveredPoint.quality_flag}
                </span>
              )}
            </div>
          ) : (
            <div className="text-xs text-slate-400 mt-0.5">
              Hover data points to inspect instant telemetry & UTC timestamps
            </div>
          )}
        </div>

        {/* Time-range Selector */}
        <div className="flex items-center gap-1 bg-slate-100 p-0.5 rounded-lg text-xs self-start sm:self-auto">
          {(["1h", "4h", "8h", "all"] as const).map((r) => (
            <button
              key={r}
              onClick={() => setTimeRange(r)}
              className={`px-2 py-1 rounded text-[11px] font-medium transition-colors ${
                timeRange === r
                  ? "bg-white text-blue-600 shadow-xs font-semibold"
                  : "text-slate-500 hover:text-slate-800"
              }`}
            >
              {r.toUpperCase()}
            </button>
          ))}
        </div>
      </div>

      {/* SVG Chart Area */}
      <div className="relative mt-2 w-full overflow-hidden">
        <svg
          viewBox={`0 0 ${width} ${height}`}
          className="w-full h-auto overflow-visible select-none"
        >
          {/* Background Grid Lines */}
          <line x1={paddingX} y1={paddingY} x2={width - paddingX} y2={paddingY} stroke="#f1f5f9" strokeWidth="1" />
          <line x1={paddingX} y1={paddingY + chartHeight / 2} x2={width - paddingX} y2={paddingY + chartHeight / 2} stroke="#f1f5f9" strokeWidth="1" />
          <line x1={paddingX} y1={height - paddingY} x2={width - paddingX} y2={height - paddingY} stroke="#f1f5f9" strokeWidth="1" />

          {/* Normal Operating Band Shading */}
          {thresholds?.normal_upper && thresholds.normal_lower !== undefined && (
            <rect
              x={paddingX}
              y={getY(thresholds.normal_upper)}
              width={chartWidth}
              height={Math.max(4, getY(thresholds.normal_lower ?? minVal) - getY(thresholds.normal_upper))}
              fill="#10B981"
              fillOpacity="0.08"
            />
          )}

          {/* Warning Upper Threshold Line */}
          {thresholds?.warning_upper && (
            <g>
              <line
                x1={paddingX}
                y1={getY(thresholds.warning_upper)}
                x2={width - paddingX}
                y2={getY(thresholds.warning_upper)}
                stroke="#F59E0B"
                strokeWidth="1.2"
                strokeDasharray="4 3"
              />
              <text x={width - paddingX + 2} y={getY(thresholds.warning_upper) + 3} fill="#D97706" fontSize="9">
                Warn: {thresholds.warning_upper}
              </text>
            </g>
          )}

          {/* Critical Upper Threshold Line */}
          {thresholds?.critical_upper && (
            <g>
              <line
                x1={paddingX}
                y1={getY(thresholds.critical_upper)}
                x2={width - paddingX}
                y2={getY(thresholds.critical_upper)}
                stroke="#EF4444"
                strokeWidth="1.5"
              />
              <text x={width - paddingX + 2} y={getY(thresholds.critical_upper) + 3} fill="#DC2626" fontSize="9" fontWeight="bold">
                Crit: {thresholds.critical_upper}
              </text>
            </g>
          )}

          {/* Critical Lower Threshold Line */}
          {thresholds?.critical_lower && (
            <g>
              <line
                x1={paddingX}
                y1={getY(thresholds.critical_lower)}
                x2={width - paddingX}
                y2={getY(thresholds.critical_lower)}
                stroke="#EF4444"
                strokeWidth="1.5"
              />
              <text x={width - paddingX + 2} y={getY(thresholds.critical_lower) + 3} fill="#DC2626" fontSize="9" fontWeight="bold">
                Crit: {thresholds.critical_lower}
              </text>
            </g>
          )}

          {/* Time Series Continuous Curve */}
          {pathD && (
            <path
              d={pathD}
              fill="none"
              stroke={color}
              strokeWidth="2"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          )}

          {/* Data Points & Quality Markers */}
          {filteredData.map((d, idx) => {
            const x = getX(idx);
            const isMissing = d.value === null;
            const isGlitch = d.quality_flag === "MALFORMED_SENSOR_GLITCH";
            const isStale = d.quality_flag === "STALE_SOURCE_LAG";
            const isWarn =
              d.value !== null &&
              ((thresholds?.warning_upper && d.value >= thresholds.warning_upper) ||
                (thresholds?.warning_lower && d.value <= thresholds.warning_lower));
            const isCrit =
              d.value !== null &&
              ((thresholds?.critical_upper && d.value >= thresholds.critical_upper) ||
                (thresholds?.critical_lower && d.value <= thresholds.critical_lower));

            const y = getY(isMissing ? minVal : d.value);

            return (
              <g
                key={idx}
                className="cursor-pointer group"
                onMouseEnter={() => setHoveredPoint(d)}
                onMouseLeave={() => setHoveredPoint(null)}
              >
                {/* Invisible hover target */}
                <circle cx={x} cy={y} r="8" fill="transparent" />

                {isMissing ? (
                  /* Missing Value Marker */
                  <circle cx={x} cy={height - paddingY} r="3.5" fill="#F59E0B" stroke="#B45309" strokeWidth="1.5" />
                ) : isGlitch ? (
                  /* Glitch Marker */
                  <circle cx={x} cy={paddingY + 8} r="4" fill="#9333EA" stroke="#581C87" strokeWidth="1.5" />
                ) : isCrit ? (
                  /* Critical Exceedance Marker */
                  <circle cx={x} cy={y} r="4.5" fill="#EF4444" stroke="#FFFFFF" strokeWidth="1.5" />
                ) : isWarn ? (
                  /* Warning Marker */
                  <circle cx={x} cy={y} r="3.5" fill="#F59E0B" stroke="#FFFFFF" strokeWidth="1" />
                ) : (
                  /* Normal small dot */
                  <circle
                    cx={x}
                    cy={y}
                    r="2"
                    fill={color}
                    className="opacity-40 group-hover:opacity-100 group-hover:r-3.5 transition-all"
                  />
                )}
              </g>
            );
          })}
        </svg>
      </div>

      {/* Legend & Quality Flags */}
      <div className="mt-2 pt-2 border-t border-slate-100 flex flex-wrap items-center justify-between text-[11px] text-slate-500 gap-y-1">
        <div className="flex items-center gap-3">
          <span className="flex items-center gap-1">
            <span className="w-2.5 h-2.5 rounded-full bg-emerald-500 inline-block"></span> Normal Band
          </span>
          <span className="flex items-center gap-1">
            <span className="w-2.5 h-2.5 rounded-full bg-amber-500 inline-block"></span> Warning
          </span>
          <span className="flex items-center gap-1">
            <span className="w-2.5 h-2.5 rounded-full bg-red-500 inline-block"></span> Critical
          </span>
        </div>
        <div className="flex items-center gap-3">
          <span className="flex items-center gap-1 text-slate-400">
            <span className="w-2 h-2 rounded-full border border-amber-600 bg-amber-200 inline-block"></span> Missing Reading
          </span>
          <span className="flex items-center gap-1 text-slate-400">
            <span className="w-2 h-2 rounded-full border border-purple-800 bg-purple-500 inline-block"></span> Glitch / Outlier
          </span>
        </div>
      </div>
    </div>
  );
};
