'use client';

import { FileText, Gavel, TrendingUp, CreditCard, Share2, AlertCircle, CheckCircle } from 'lucide-react';

interface EvidenceItem {
  source: string;
  description: string;
  weight: number;
  raw_data?: Record<string, any>;
}

interface EvidencePanelProps {
  evidence: EvidenceItem[];
}

const sourceConfig = {
  CAMPAIGN_STATUS: { icon: FileText, color: 'text-blue-600', bg: 'bg-blue-50', label: 'Campaign Status' },
  POLICY: { icon: Gavel, color: 'text-purple-600', bg: 'bg-purple-50', label: 'Policy' },
  PERFORMANCE: { icon: TrendingUp, color: 'text-green-600', bg: 'bg-green-50', label: 'Performance' },
  BILLING: { icon: CreditCard, color: 'text-amber-600', bg: 'bg-amber-50', label: 'Billing' },
  SHARED_CONFIG: { icon: Share2, color: 'text-orange-600', bg: 'bg-orange-50', label: 'Shared Config' },
};

const weightLabels = {
  high: { threshold: 0.25, label: 'Strong', color: 'text-green-700 bg-green-100' },
  medium: { threshold: 0.15, label: 'Moderate', color: 'text-amber-700 bg-amber-100' },
  low: { threshold: 0, label: 'Weak', color: 'text-gray-700 bg-gray-100' },
};

export function EvidencePanel({ evidence }: EvidencePanelProps) {
  if (!evidence || evidence.length === 0) {
    return (
      <div className="bg-white rounded-xl border border-gray-200 p-6">
        <p className="text-gray-500 text-center py-4">No evidence available</p>
      </div>
    );
  }

  const grouped = evidence.reduce((acc, item) => {
    if (!acc[item.source]) acc[item.source] = [];
    acc[item.source].push(item);
    return acc;
  }, {} as Record<string, EvidenceItem[]>);

  return (
    <div className="bg-white rounded-xl border border-gray-200 p-6">
      <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
        <FileText className="w-5 h-5 text-primary-600" />
        Evidence Chain ({evidence.length} items)
      </h3>
      <div className="space-y-4">
        {Object.entries(grouped).map(([source, items]) => {
          const config = sourceConfig[source as keyof typeof sourceConfig] || sourceConfig.CAMPAIGN_STATUS;
          const Icon = config.icon;

          return (
            <div key={source} className="border border-gray-100 rounded-lg overflow-hidden">
              <div className={`px-4 py-3 ${config.bg} border-b border-gray-100`}>
                <div className="flex items-center gap-2">
                  <Icon className={`w-5 h-5 ${config.color}`} />
                  <span className="font-medium text-gray-900">{config.label}</span>
                  <span className="px-2 py-0.5 text-xs font-medium bg-white/50 rounded-full">
                    {items.length} item{items.length !== 1 ? 's' : ''}
                  </span>
                </div>
              </div>
              <div className="p-4 space-y-3">
                {items.map((item, idx) => {
                  let weightClass = weightLabels.low;
                  if (item.weight >= weightLabels.high.threshold) weightClass = weightLabels.high;
                  else if (item.weight >= weightLabels.medium.threshold) weightClass = weightLabels.medium;

                  return (
                    <div key={idx} className="flex items-start gap-3 p-3 bg-gray-50 rounded-lg">
                      <div className="flex-shrink-0 w-8 h-8 rounded-full bg-white border border-gray-200 flex items-center justify-center">
                        <CheckCircle className="w-4 h-4 text-green-600" />
                      </div>
                      <div className="flex-1 min-w-0">
                        <p className="text-sm text-gray-900">{item.description}</p>
                        <div className="flex items-center gap-3 mt-2">
                          <span className={`px-2 py-0.5 text-xs font-medium rounded-full ${weightClass}`}>
                            {weightClass.label} ({Math.round(item.weight * 100)}%)
                          </span>
                          {item.raw_data && (
                            <button className="text-xs text-primary-600 hover:underline">
                              View raw data
                            </button>
                          )}
                        </div>
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}