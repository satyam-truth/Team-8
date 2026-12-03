import axios, { AxiosInstance, AxiosError } from 'axios';

// Types
export interface IntakeRequest {
  issue_description: string;
  campaign_ids: string[];
  customer_id: string;
  user_id: string;
  urgency: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
  additional_context?: Record<string, any>;
}

export interface IntakeResponse {
  case_id: string;
  status: string;
  message: string;
  campaigns_found: number;
  signals_requested: string[];
}

export interface SignalPackage {
  case_id: string;
  campaign_statuses: CampaignStatusSignal[];
  policy_signals: PolicySignal[];
  performance_signals: PerformanceSignal[];
  billing_signals: BillingSignal[];
  shared_configs: SharedConfigSignal[];
  cross_campaign_impact: ImpactAssessment;
  gathered_at: string;
}

export interface CampaignStatusSignal {
  campaign_id: string;
  status: string;
  serving_status: string;
  budget_status?: string;
  policy_summary?: string;
  last_updated: string;
}

export interface PolicyFinding {
  resource_id: string;
  resource_type: string;
  policy_topic: string;
  status: string;
  evidence?: string;
  appealable: boolean;
  external_policy_name?: string;
}

export interface PolicySignal {
  campaign_id: string;
  findings: PolicyFinding[];
  has_disapproved: boolean;
  has_restricted: boolean;
}

export interface PerformanceMetrics {
  period: string;
  impressions: number;
  clicks: number;
  cost_micros: number;
  conversions: number;
  conversion_value: number;
  ctr: number;
  cpc: number;
  cpa: number;
  roas: number;
  impression_share?: number;
  top_impression_share?: number;
  absolute_top_impression_share?: number;
}

export interface PerformanceSignal {
  campaign_id: string;
  current_period: PerformanceMetrics;
  previous_period: PerformanceMetrics;
  trend: Record<string, number>;
  significant_changes: string[];
}

export interface BillingSignal {
  customer_id: string;
  account_status: string;
  payment_method_status: string;
  current_balance_micros: number;
  credit_limit_micros?: number;
  has_payment_failure: boolean;
  last_payment_date?: string;
  budget_utilization_pct?: number;
}

export interface SharedConfigSignal {
  config_type: string;
  resource_id: string;
  resource_name: string;
  shared_campaigns: string[];
  details: Record<string, any>;
}

export interface ImpactAssessment {
  affected_campaigns: string[];
  shared_dependencies: SharedConfigSignal[];
  blast_radius: number;
  risk_level: string;
  description: string;
}

export interface DiagnosisResult {
  case_id: string;
  root_cause: RootCause;
  confidence: number;
  evidence_chain: Evidence[];
  alternative_explanations: AlternativeExplanation[];
  uncertainties: UncertaintyFlag[];
  impact_radius: ImpactRadius;
  recommended_tier: string;
  tier_rationale: string;
  diagnosed_at: string;
}

export interface RootCause {
  issue_type: string;
  description: string;
  primary_campaign_id?: string;
  contributing_factors: string[];
}

export interface Evidence {
  source: string;
  description: string;
  weight: number;
  raw_data?: Record<string, any>;
}

export interface AlternativeExplanation {
  description: string;
  likelihood: number;
  distinguishing_evidence: string[];
}

export interface UncertaintyFlag {
  type: string;
  description: string;
  impact_on_diagnosis: string;
  recommended_action: string;
}

export interface ImpactRadius {
  directly_affected: string[];
  potentially_affected: string[];
  blast_radius_score: number;
  description: string;
}

export interface TierSelectionRequest {
  diagnosis: DiagnosisResult;
  user_permissions: string[];
  user_role: string;
}

export interface TierSelectionResponse {
  selected_tier: string;
  rationale: string;
  required_permissions: string[];
  user_has_permissions: boolean;
  escalation_reason?: string;
}

export interface ActionProposal {
  id: string;
  tier: string;
  action_type: string;
  description: string;
  target_campaigns: string[];
  parameters: Record<string, any>;
  risk_level: string;
  expected_impact: Record<string, any>;
  requires_approval: boolean;
  guardrails: Record<string, any>;
  estimated_execution_time_seconds: number;
}

export interface ActionExecutionRequest {
  action_id: string;
  user_id: string;
  approval_token?: string;
}

export interface ActionExecutionResult {
  action_id: string;
  status: string;
  executed_at: string;
  api_response?: Record<string, any>;
  error_message?: string;
  rollback_available: boolean;
}

export interface ValidationResult {
  action_id: string;
  status: string;
  comparisons: MetricComparison[];
  overall_improvement: boolean;
  rollback_triggered: boolean;
  rollback_reason?: string;
  details: string;
  validated_at: string;
}

export interface MetricComparison {
  metric: string;
  before: number;
  after: number;
  change_pct: number;
  statistically_significant: boolean;
  p_value?: number;
}

export interface EscalationRequest {
  case_id: string;
  diagnosis: DiagnosisResult;
  actions_attempted: ActionAttempt[];
  reason: string;
  priority: 'P1' | 'P2' | 'P3' | 'P4';
}

export interface EscalationResponse {
  escalation_id: string;
  case_id: string;
  status: string;
  queue_position: number;
  estimated_wait_time_minutes: number;
  specialist_assigned?: string;
}

export interface ActionAttempt {
  action_id: string;
  action_type: string;
  description: string;
  status: string;
  executed_at: string;
  result_summary: string;
}

export interface CaseSummary {
  case_id: string;
  created_at: string;
  updated_at: string;
  issue_type: string;
  status: string;
  tier_used: string;
  campaigns_affected: string[];
  resolution_summary?: string;
  total_actions: number;
  successful_actions: number;
}

// API Client
class ApiClient {
  private client: AxiosInstance;

  constructor() {
    this.client = axios.create({
      baseURL: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000',
      headers: {
        'Content-Type': 'application/json',
      },
      timeout: 30000,
    });

    // Request interceptor for auth
    this.client.interceptors.request.use((config) => {
      const token = localStorage.getItem('auth_token');
      if (token) {
        config.headers.Authorization = `Bearer ${token}`;
      }
      return config;
    });

    // Response interceptor for error handling
    this.client.interceptors.response.use(
      (response) => response,
      (error: AxiosError) => {
        if (error.response?.status === 401) {
          // Handle auth error
          localStorage.removeItem('auth_token');
          window.location.href = '/login';
        }
        return Promise.reject(error);
      }
    );
  }

  // Intake
  async createIntake(request: IntakeRequest): Promise<IntakeResponse> {
    const response = await this.client.post('/api/v1/intake', request);
    return response.data;
  }

  async getIntake(caseId: string) {
    const response = await this.client.get(`/api/v1/intake/${caseId}`);
    return response.data;
  }

  // Signals
  async gatherSignals(
    campaignIds: string[],
    customerId: string,
    issueContext?: Record<string, any>
  ): Promise<SignalPackage> {
    const response = await this.client.post('/api/v1/signals/gather', {
      campaign_ids: campaignIds,
      customer_id: customerId,
      issue_context: issueContext,
    });
    return response.data;
  }

  // Diagnosis
  async createDiagnosis(signals: SignalPackage): Promise<DiagnosisResult> {
    const response = await this.client.post('/api/v1/diagnosis', signals);
    return response.data;
  }

  // Tiers
  async selectTier(request: TierSelectionRequest): Promise<TierSelectionResponse> {
    const response = await this.client.post('/api/v1/tier/select', request);
    return response.data;
  }

  async getTierActions(tier: string, caseId: string): Promise<{ tier: string; actions: ActionProposal[] }> {
    const response = await this.client.get(`/api/v1/tier/${tier}/actions`, {
      params: { case_id: caseId },
    });
    return response.data;
  }

  // Actions
  async executeAction(request: ActionExecutionRequest): Promise<ActionExecutionResult> {
    const response = await this.client.post('/api/v1/actions/execute', request);
    return response.data;
  }

  async proposeActions(tier: string, caseId: string): Promise<ActionProposal[]> {
    const response = await this.client.post('/api/v1/actions/propose', null, {
      params: { tier, case_id: caseId },
    });
    return response.data;
  }

  // Validation
  async validateAction(
    actionResult: ActionExecutionResult,
    targetCampaigns: string[],
    customerId: string,
    diagnosisId: string
  ): Promise<ValidationResult> {
    const response = await this.client.post('/api/v1/validation/validate', {
      action_result: actionResult,
      target_campaigns: targetCampaigns,
      customer_id: customerId,
      diagnosis_id: diagnosisId,
    });
    return response.data;
  }

  // Escalation
  async createEscalation(request: EscalationRequest): Promise<EscalationResponse> {
    const response = await this.client.post('/api/v1/escalation', request);
    return response.data;
  }

  async getQueueStatus() {
    const response = await this.client.get('/api/v1/escalation/queue/status');
    return response.data;
  }

  // Health
  async healthCheck() {
    const response = await this.client.get('/api/v1/health');
    return response.data;
  }
}

export const api = new ApiClient();