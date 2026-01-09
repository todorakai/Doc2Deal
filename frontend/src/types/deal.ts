/**
 * Doc2Deal TypeScript Types
 * Matches backend Pydantic models
 */

export interface InterestRate {
    base_rate: string;
    margin: number;
    all_in_rate: number | null;
    floor: number | null;
}

export interface Covenant {
    id: string;
    deal_id: string;
    name: string;
    type: 'financial' | 'operational' | 'reporting';
    description: string | null;
    threshold_value: number | null;
    threshold_operator: 'gte' | 'lte' | 'eq' | 'between' | null;
    threshold_max: number | null;
    test_frequency: 'quarterly' | 'annually' | 'monthly' | 'semi-annually' | null;
    next_test_date: string | null;
    cure_period_days: number;
    created_at: string;
}

export interface ReportingDate {
    id: string;
    deal_id: string;
    report_type: string;
    due_date: string;
    frequency: string | null;
    description: string | null;
    created_at: string;
}

export interface Deal {
    id: string;
    document_id: string | null;
    borrower_name: string;
    facility_type: string | null;
    loan_amount: number;
    currency: string;
    interest_rate: InterestRate;
    maturity_date: string | null;
    signing_date: string | null;
    availability_date: string | null;
    status: 'active' | 'archived';
    ai_extracted: boolean;
    created_at: string;
    updated_at: string;
    covenants: Covenant[];
    reporting_dates: ReportingDate[];
}

export interface DealSummary {
    id: string;
    borrower_name: string;
    facility_type: string | null;
    loan_amount: number;
    currency: string;
    status: string;
    created_at: string;
}

export interface CovenantStatus {
    covenant: Covenant;
    status: 'compliant' | 'warning' | 'breach';
    days_until_test: number | null;
    simulated_value: number | null;
    remediation_steps: string[];
}

export interface TermSheet {
    deal_id: string;
    borrower_name: string;
    facility_type: string | null;
    loan_amount: string;
    currency: string;
    base_rate: string;
    margin: string;
    all_in_rate: string | null;
    maturity_date: string | null;
    signing_date: string | null;
    availability_date: string | null;
    covenants_summary: CovenantSummary[];
    reporting_summary: ReportingSummary[];
}

export interface CovenantSummary {
    name: string;
    type: string;
    threshold: string;
    frequency: string;
}

export interface ReportingSummary {
    type: string;
    due_date: string;
    frequency: string;
}

export interface ExportUrls {
    csv_url: string;
    pdf_url: string;
}

export interface SimulationRequest {
    metrics: Record<string, number>;
}
