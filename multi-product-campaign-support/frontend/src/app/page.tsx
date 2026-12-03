'use client';

import { useState } from 'react';
import Link from 'next/link';
import {
  LayoutDashboard,
  MousePointerClick,
  Cpu,
  UserCog,
  Search,
  FileText,
  History,
  Settings,
  AlertTriangle,
  TrendingUp,
  Shield,
  Zap,
} from 'lucide-react';
import { TierBadge } from '@/components/tiers/TierBadge';
import { ConfidenceMeter } from '@/components/diagnosis/ConfidenceMeter';
import { EvidencePanel } from '@/components/diagnosis/EvidencePanel';
import { ImpactRadius } from '@/components/diagnosis/ImpactRadius';

const mockCase = {
  id: 'CASE_20241203_143022_A1B2C3',
  status: 'DIAGNOSED',
  issueDescription: 'My campaigns are not delivering as expected and conversions dropped significantly over the past week.',
  campaigns: ['CAMPAIGN_001', 'CAMPAIGN_002', 'CAMPAIGN_003'],
  createdAt: '2024-12-03T14:30:22Z',
  diagnosis: {
    rootCause: {
      issueType: 'PERFORMANCE_DECLINE',
      description: 'Performance decline detected for campaign CAMPAIGN_001: 27% drop in conversions, 23% increase in CPA',
      primaryCampaignId: 'CAMPAIGN_001',
      contributingFactors: ['conversions', 'cpa', 'ctr'],
    },
    confidence: 78,
    evidenceChain: [
      { source: 'PERFORMANCE', description: 'conversions decline of -27.0% for campaign CAMPAIGN_001', weight: 0.3 },
      { source: 'PERFORMANCE', description: 'cpa increase of 23.5% for campaign CAMPAIGN_001', weight: 0.25 },
      { source: 'CAMPAIGN_STATUS', description: 'Campaign CAMPAIGN_001 is ENABLED', weight: 0.1 },
      { source: 'SHARED_CONFIG', description: 'Shared SHARED_BUDGET: Holiday Season Budget across 2 campaigns', weight: 0.1 },
    ],
    alternativeExplanations: [
      { description: 'Performance change may be due to seasonal trends', likelihood: 0.4, distinguishingEvidence: ['Compare year-over-year data', 'Check industry benchmarks'] },
    ],
    uncertainties: [
      { type: 'MISSING_DATA', description: 'No year-over-year comparison available', impactOnDiagnosis: 'Cannot rule out seasonality', recommendedAction: 'Enable extended date range reporting' },
    ],
    impactRadius: {
      directlyAffected: ['CAMPAIGN_001'],
      potentiallyAffected: ['CAMPAIGN_002'],
      blastRadiusScore: 25,
      description: '1 directly affected, 1 potentially affected via shared configs',
    },
    recommendedTier: 'SELF_HEAL',
    tierRationale: 'Performance diagnosis with 78% confidence. Guarded optimization with statistical validation required.',
  },
};

const tiers = [
  {
    id: 'SELF_SERVICE',
    label: 'Self Service',
    description: 'One-click checks and basic fixes',
    icon: MousePointerClick,
    color: 'bg-blue-100 text-blue-700 border-blue-200',
    iconColor: 'text-blue-600',
    actions: ['Resume paused campaigns', 'Fix budget settings', 'Update targeting', 'User-approved only'],
  },
  {
    id: 'SELF_HEAL',
    label: 'Self Heal',
    description: 'Automated analysis and guarded optimization',
    icon: Cpu,
    color: 'bg-amber-100 text-amber-700 border-amber-200',
    iconColor: 'text-amber-600',
    actions: ['Bid adjustments (±15%)', 'Budget reallocation (±20%)', 'Audience expansion', 'Requires approval + validation'],
  },
  {
    id: 'AGENT_ASSISTED',
    label: 'Agent Assisted',
    description: 'Human specialist for complex cases',
    icon: UserCog,
    color: 'bg-red-100 text-red-700 border-red-200',
    iconColor: 'text-red-600',
    actions: ['Cross-product issues', 'Policy exceptions', 'Complex optimization', 'Full specialist handoff'],
  },
];

export default function Dashboard() {
  const [activeTab, setActiveTab] = useState<'overview' | 'diagnosis' | 'tiers' | 'history'>('overview');

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center gap-3">
              <div className="p-2 bg-primary-100 rounded-lg">
                <Zap className="w-6 h-6 text-primary-600" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-gray-900">Campaign Support</h1>
                <p className="text-xs text-gray-500">Multi-Product Assistant</p>
              </div>
            </div>
            <nav className="flex items-center gap-1">
              {[
                { id: 'overview', label: 'Overview', icon: LayoutDashboard },
                { id: 'diagnosis', label: 'Diagnosis', icon: Search },
                { id: 'tiers', label: 'Support Tiers', icon: Shield },
                { id: 'history', label: 'History', icon: History },
              ].map((tab) => (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id as any)}
                  className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                    activeTab === tab.id
                      ? 'bg-primary-50 text-primary-700'
                      : 'text-gray-600 hover:bg-gray-100'
                  }`}
                >
                  <tab.icon className="w-4 h-4" />
                  {tab.label}
                </button>
              ))}
            </nav>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {activeTab === 'overview' && <OverviewTab caseData={mockCase} />}
        {activeTab === 'diagnosis' && <DiagnosisTab caseData={mockCase} />}
        {activeTab === 'tiers' && <TiersTab />}
        {activeTab === 'history' && <HistoryTab />}
      </main>
    </div>
  );
}

function OverviewTab({ caseData }: { caseData: typeof mockCase }) {
  return (
    <div className="space-y-6 animate-fade-in">
      {/* Case Header */}
      <div className="bg-white rounded-xl border border-gray-200 p-6">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div>
            <h2 className="text-2xl font-bold text-gray-900">Case {caseData.id}</h2>
            <p className="text-gray-600 mt-1">{caseData.issueDescription}</p>
          </div>
          <div className="flex items-center gap-4">
            <TierBadge tier={caseData.diagnosis.recommendedTier as any} size="lg" />
            <div className="text-right">
              <p className="text-sm text-gray-500">Confidence</p>
              <ConfidenceMeter value={caseData.diagnosis.confidence} size="lg" />
            </div>
          </div>
        </div>
      </div>

      {/* Key Metrics */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCard
          title="Campaigns Affected"
          value={caseData.campaigns.length}
          icon={TrendingUp}
          iconColor="text-blue-600"
          bgColor="bg-blue-50"
        />
        <MetricCard
          title="Blast Radius"
          value={`${caseData.diagnosis.impactRadius.blastRadiusScore}/100`}
          icon={AlertTriangle}
          iconColor="text-amber-600"
          bgColor="bg-amber-50"
        />
        <MetricCard
          title="Evidence Items"
          value={caseData.diagnosis.evidenceChain.length}
          icon={FileText}
          iconColor="text-green-600"
          bgColor="bg-green-50"
        />
        <MetricCard
          title="Recommended Tier"
          value={caseData.diagnosis.recommendedTier.replace('_', ' ')}
          icon={Shield}
          iconColor="text-purple-600"
          bgColor="bg-purple-50"
        />
      </div>

      {/* Quick Actions */}
      <div className="bg-white rounded-xl border border-gray-200 p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Quick Actions</h3>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <Link
            href="/diagnosis"
            className="p-4 border border-gray-200 rounded-lg hover:border-primary-300 hover:bg-primary-50 transition-colors"
          >
            <div className="flex items-center gap-3">
              <div className="p-2 bg-primary-100 rounded-lg">
                <Search className="w-5 h-5 text-primary-600" />
              </div>
              <div>
                <p className="font-medium text-gray-900">View Full Diagnosis</p>
                <p className="text-sm text-gray-500">Evidence, alternatives, uncertainties</p>
              </div>
            </div>
          </Link>
          <Link
            href="/tiers/self-heal"
            className="p-4 border border-gray-200 rounded-lg hover:border-amber-300 hover:bg-amber-50 transition-colors"
          >
            <div className="flex items-center gap-3">
              <div className="p-2 bg-amber-100 rounded-lg">
                <Cpu className="w-5 h-5 text-amber-600" />
              </div>
              <div>
                <p className="font-medium text-gray-900">Start Self Heal</p>
                <p className="text-sm text-gray-500">Guarded optimization with approval</p>
              </div>
            </div>
          </Link>
          <Link
            href="/escalation"
            className="p-4 border border-gray-200 rounded-lg hover:border-red-300 hover:bg-red-50 transition-colors"
          >
            <div className="flex items-center gap-3">
              <div className="p-2 bg-red-100 rounded-lg">
                <UserCog className="w-5 h-5 text-red-600" />
              </div>
              <div>
                <p className="font-medium text-gray-900">Escalate to Specialist</p>
                <p className="text-sm text-gray-500">Create structured handoff package</p>
              </div>
            </div>
          </Link>
        </div>
      </div>

      {/* Campaigns Overview */}
      <div className="bg-white rounded-xl border border-gray-200 p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Affected Campaigns</h3>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="text-left text-sm text-gray-500 border-b border-gray-200">
                <th className="pb-3 font-medium">Campaign</th>
                <th className="pb-3 font-medium">Status</th>
                <th className="pb-3 font-medium">Serving</th>
                <th className="pb-3 font-medium">Impact</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {caseData.campaigns.map((campaign, idx) => (
                <tr key={campaign} className="hover:bg-gray-50">
                  <td className="py-3 font-medium text-gray-900">{campaign}</td>
                  <td className="py-3">
                    <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
                      {idx === 1 ? 'PAUSED' : 'ENABLED'}
                    </span>
                  </td>
                  <td className="py-3">
                    <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
                      {idx === 2 ? 'LIMITED_BY_POLICY' : 'ELIGIBLE'}
                    </span>
                  </td>
                  <td className="py-3">
                    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                      caseData.diagnosis.impactRadius.directlyAffected.includes(campaign)
                        ? 'bg-red-100 text-red-800'
                        : 'bg-amber-100 text-amber-800'
                    }`}>
                      {caseData.diagnosis.impactRadius.directlyAffected.includes(campaign) ? 'Direct' : 'Potential'}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

function DiagnosisTab({ caseData }: { caseData: typeof mockCase }) {
  return (
    <div className="space-y-6 animate-fade-in">
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-bold text-gray-900">Diagnosis Details</h2>
        <TierBadge tier={caseData.diagnosis.recommendedTier as any} size="lg" />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-6">
          <EvidencePanel evidence={caseData.diagnosis.evidenceChain} />
          <div className="bg-white rounded-xl border border-gray-200 p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Alternative Explanations</h3>
            <div className="space-y-3">
              {caseData.diagnosis.alternativeExplanations.map((alt, idx) => (
                <div key={idx} className="p-4 border border-gray-200 rounded-lg">
                  <p className="font-medium text-gray-900">{alt.description}</p>
                  <div className="flex items-center gap-4 mt-2 text-sm text-gray-600">
                    <span>Likelihood: {Math.round(alt.likelihood * 100)}%</span>
                    <span>Evidence: {alt.distinguishingEvidence.join(', ')}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
          {caseData.diagnosis.uncertainties.length > 0 && (
            <div className="bg-white rounded-xl border border-gray-200 p-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
                <AlertTriangle className="w-5 h-5 text-amber-600" />
                Uncertainties & Missing Data
              </h3>
              <div className="space-y-3">
                {caseData.diagnosis.uncertainties.map((unc, idx) => (
                  <div key={idx} className="p-4 border border-amber-200 rounded-lg bg-amber-50">
                    <p className="font-medium text-amber-900">{unc.description}</p>
                    <p className="text-sm text-amber-700 mt-1">Impact: {unc.impactOnDiagnosis}</p>
                    <p className="text-sm text-amber-700 mt-1">Action: {unc.recommendedAction}</p>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        <div className="space-y-6">
          <ConfidenceMeter value={caseData.diagnosis.confidence} size="xl" showLabel />
          <ImpactRadius impact={caseData.diagnosis.impactRadius} />
          <div className="bg-white rounded-xl border border-gray-200 p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Tier Rationale</h3>
            <p className="text-gray-600">{caseData.diagnosis.tierRationale}</p>
          </div>
        </div>
      </div>
    </div>
  );
}

function TiersTab() {
  return (
    <div className="space-y-6 animate-fade-in">
      <h2 className="text-2xl font-bold text-gray-900">Support Tiers</h2>
      <p className="text-gray-600">Three-tier support journey: Self Service → Self Heal → Agent Assisted</p>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {tiers.map((tier) => (
          <div
            key={tier.id}
            className={`bg-white rounded-xl border-2 ${tier.color} p-6 hover:shadow-lg transition-shadow`}
          >
            <div className="flex items-center gap-3 mb-4">
              <div className={`p-3 rounded-xl ${tier.color.replace('text-', 'bg-').replace('border-', 'bg-')} `}>
                <tier.icon className={`w-6 h-6 ${tier.iconColor}`} />
              </div>
              <div>
                <h3 className="text-xl font-bold text-gray-900">{tier.label}</h3>
                <p className="text-sm text-gray-600">{tier.description}</p>
              </div>
            </div>
            <ul className="space-y-2">
              {tier.actions.map((action, idx) => (
                <li key={idx} className="flex items-center gap-2 text-sm text-gray-600">
                  <span className="w-1.5 h-1.5 rounded-full bg-current" />
                  {action}
                </li>
              ))}
            </ul>
          </div>
        ))}
      </div>

      {/* Decision Flow */}
      <div className="bg-white rounded-xl border border-gray-200 p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Tier Selection Logic</h3>
        <div className="overflow-x-auto">
          <pre className="text-sm text-gray-600 bg-gray-50 p-4 rounded-lg font-mono">
{`IF risk_level == CRITICAL OR policy_sensitive OR cross_campaign_impact HIGH
    → AGENT_ASSISTED
ELSE IF confidence >= 85% AND blast_radius <= 20 AND simple_fix
    → SELF_SERVICE
ELSE IF confidence >= 70% AND optimization_opportunity
    → SELF_HEAL (with approval gate)
ELSE
    → AGENT_ASSISTED`}
          </pre>
        </div>
      </div>
    </div>
  );
}

function HistoryTab() {
  const mockHistory = [
    { id: 'CASE_001', date: '2024-11-28', issue: 'Campaign Not Serving', tier: 'SELF_SERVICE', status: 'RESOLVED', campaigns: 1 },
    { id: 'CASE_002', date: '2024-11-25', issue: 'Policy Violation', tier: 'AGENT_ASSISTED', status: 'ESCALATED', campaigns: 2 },
    { id: 'CASE_003', date: '2024-11-20', issue: 'Performance Decline', tier: 'SELF_HEAL', status: 'RESOLVED', campaigns: 3 },
  ];

  return (
    <div className="space-y-6 animate-fade-in">
      <h2 className="text-2xl font-bold text-gray-900">Case History</h2>
      <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
        <table className="w-full">
          <thead className="bg-gray-50">
            <tr className="text-left text-sm text-gray-500">
              <th className="p-4 font-medium">Case ID</th>
              <th className="p-4 font-medium">Date</th>
              <th className="p-4 font-medium">Issue Type</th>
              <th className="p-4 font-medium">Tier Used</th>
              <th className="p-4 font-medium">Campaigns</th>
              <th className="p-4 font-medium">Status</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100">
            {mockHistory.map((caseItem) => (
              <tr key={caseItem.id} className="hover:bg-gray-50">
                <td className="p-4 font-mono text-sm text-gray-900">{caseItem.id}</td>
                <td className="p-4 text-sm text-gray-600">{caseItem.date}</td>
                <td className="p-4 text-sm text-gray-900">{caseItem.issue}</td>
                <td className="p-4"><TierBadge tier={caseItem.tier as any} size="sm" /></td>
                <td className="p-4 text-sm text-gray-600">{caseItem.campaigns}</td>
                <td className="p-4">
                  <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                    caseItem.status === 'RESOLVED' ? 'bg-green-100 text-green-800' :
                    caseItem.status === 'ESCALATED' ? 'bg-red-100 text-red-800' :
                    'bg-amber-100 text-amber-800'
                  }`}>
                    {caseItem.status}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

function MetricCard({
  title,
  value,
  icon: Icon,
  iconColor,
  bgColor,
}: {
  title: string;
  value: string | number;
  icon: React.ComponentType<{ className?: string }>;
  iconColor: string;
  bgColor: string;
}) {
  return (
    <div className={`bg-white rounded-xl border border-gray-200 p-6`}>
      <div className="flex items-center justify-between">
        <div>
          <p className="text-sm text-gray-500">{title}</p>
          <p className="text-2xl font-bold text-gray-900 mt-1">{value}</p>
        </div>
        <div className={`p-3 rounded-xl ${bgColor}`}>
          <Icon className={`w-6 h-6 ${iconColor}`} />
        </div>
      </div>
    </div>
  );
}