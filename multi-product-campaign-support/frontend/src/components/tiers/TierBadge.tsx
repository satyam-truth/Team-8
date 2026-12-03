'use client';

import { SupportTier } from '@/shared/constants/tiers';

interface TierBadgeProps {
  tier: SupportTier;
  size?: 'sm' | 'md' | 'lg';
  showIcon?: boolean;
}

const tierConfig = {
  SELF_SERVICE: {
    label: 'Self Service',
    color: 'bg-blue-100 text-blue-700 border-blue-200',
    iconColor: 'text-blue-600',
  },
  SELF_HEAL: {
    label: 'Self Heal',
    color: 'bg-amber-100 text-amber-700 border-amber-200',
    iconColor: 'text-amber-600',
  },
  AGENT_ASSISTED: {
    label: 'Agent Assisted',
    color: 'bg-red-100 text-red-700 border-red-200',
    iconColor: 'text-red-600',
  },
};

const sizeClasses = {
  sm: 'px-2 py-1 text-xs',
  md: 'px-3 py-1.5 text-sm',
  lg: 'px-4 py-2 text-base',
};

const iconSizes = {
  sm: 'w-3 h-3',
  md: 'w-4 h-4',
  lg: 'w-5 h-5',
};

export function TierBadge({ tier, size = 'md', showIcon = true }: TierBadgeProps) {
  const config = tierConfig[tier];

  if (!config) {
    return (
      <span className={`inline-flex items-center gap-1.5 rounded-full border ${sizeClasses[size]} bg-gray-100 text-gray-700 border-gray-200`}>
        {tier}
      </span>
    );
  }

  return (
    <span className={`inline-flex items-center gap-1.5 rounded-full border font-medium ${sizeClasses[size]} ${config.color}`}>
      {showIcon && (
        <svg className={`${iconSizes[size]} ${config.iconColor}`} fill="currentColor" viewBox="0 0 20 20">
          {tier === 'SELF_SERVICE' && (
            <path d="M10.394 2.08a1 1 0 00-.788 0l-7 3a1 1 0 000 1.84L5.25 8.051a.999.999 0 01.356-.257l4-1.714a1 1 0 11.788 1.838L7.667 9.088l1.94.831a1 1 0 00.787 0l7-3a1 1 0 000-1.838l-7-3zM3.31 9.397L5 10.12v4.102a8.969 8.969 0 00-1.05-.174 1 1 0 01-.89-.89 11.115 11.115 0 01.25-3.762zM9.3 16.573A9.026 9.026 0 007 14.935v-3.957l1.818.78a3 3 0 002.364 0l5.508-2.361a11.026 11.026 0 01.25 3.762 1 1 0 01-.89.89 8.968 8.968 0 00-5.35 2.524 1 1 0 01-1.4 0zM6 18a1 1 0 001-1v-2.065a8.935 8.935 0 005.177 1.256.5.5 0 01.574 0A8.935 8.935 0 0013 14.935V17a1 1 0 001 1v2a1 1 0 01-1 1H7a1 1 0 01-1-1v-2z" />
          )}
          {tier === 'SELF_HEAL' && (
            <path d="M2 6a2 2 0 012-2h5l2 2h7a2 2 0 012 2v8a2 2 0 01-2 2H4a2 2 0 01-2-2V6zM5 8a1 1 0 011-1h2a1 1 0 011 1v2H5V8zm4 4a1 1 0 011-1h2a1 1 0 011 1v2H9v-2zm4-4a1 1 0 011-1h2a1 1 0 011 1v2h-2V8zm0 4a1 1 0 011-1h2a1 1 0 011 1v2h-2v-2z" />
          )}
          {tier === 'AGENT_ASSISTED' && (
            <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-8-6a.5.5 0 01.5.5v4a.5.5 0 01-1 0v-4A.5.5 0 0110 4zm0 10a.5.5 0 01.5.5v1a.5.5 0 01-1 0v-1A.5.5 0 0110 14zM6.5 10a.5.5 0 01.5-.5h3a.5.5 0 010 1h-3a.5.5 0 01-.5-.5z" clipRule="evenodd" />
          )}
        </svg>
      )}
      <span>{config.label}</span>
    </span>
  );
}