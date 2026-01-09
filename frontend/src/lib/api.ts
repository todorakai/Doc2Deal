/**
 * Doc2Deal API Client
 * Handles all communication with the FastAPI backend
 */

import type {
    Deal,
    DealSummary,
    CovenantStatus,
    TermSheet,
    ExportUrls,
    SimulationRequest
} from '@/types/deal';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

class ApiError extends Error {
    constructor(
        public status: number,
        public detail: string
    ) {
        super(detail);
        this.name = 'ApiError';
    }
}

async function handleResponse<T>(response: Response): Promise<T> {
    if (!response.ok) {
        const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
        throw new ApiError(response.status, error.detail || 'Request failed');
    }
    return response.json();
}

export const api = {
    /**
     * Upload a PDF document and extract deal data
     */
    async uploadDocument(file: File): Promise<Deal> {
        const formData = new FormData();
        formData.append('file', file);

        const response = await fetch(`${API_BASE_URL}/api/documents/upload`, {
            method: 'POST',
            body: formData
        });

        return handleResponse<Deal>(response);
    },

    /**
     * List all deals with optional search filter
     */
    async listDeals(search?: string): Promise<DealSummary[]> {
        const params = new URLSearchParams();
        if (search) params.append('search', search);

        const url = `${API_BASE_URL}/api/deals${params.toString() ? `?${params}` : ''}`;
        const response = await fetch(url);

        return handleResponse<DealSummary[]>(response);
    },

    /**
     * Get a deal by ID with all related data
     */
    async getDeal(dealId: string): Promise<Deal> {
        const response = await fetch(`${API_BASE_URL}/api/deals/${dealId}`);
        return handleResponse<Deal>(response);
    },

    /**
     * Delete a deal
     */
    async deleteDeal(dealId: string): Promise<void> {
        const response = await fetch(`${API_BASE_URL}/api/deals/${dealId}`, {
            method: 'DELETE'
        });

        if (!response.ok) {
            const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
            throw new ApiError(response.status, error.detail || 'Delete failed');
        }
    },

    /**
     * Get term sheet data for a deal
     */
    async getTermSheet(dealId: string): Promise<TermSheet> {
        const response = await fetch(`${API_BASE_URL}/api/deals/${dealId}/term-sheet`);
        return handleResponse<TermSheet>(response);
    },

    /**
     * Get covenant status for a deal
     */
    async getCovenantStatus(dealId: string): Promise<CovenantStatus[]> {
        const response = await fetch(`${API_BASE_URL}/api/deals/${dealId}/covenants/status`);
        return handleResponse<CovenantStatus[]>(response);
    },

    /**
     * Simulate covenant breaches with provided metrics
     */
    async simulateCovenants(
        dealId: string,
        request: SimulationRequest
    ): Promise<CovenantStatus[]> {
        const response = await fetch(`${API_BASE_URL}/api/deals/${dealId}/simulate`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(request)
        });

        return handleResponse<CovenantStatus[]>(response);
    },

    /**
     * Get export URLs for CSV and PDF
     */
    async getExportUrls(dealId: string): Promise<ExportUrls> {
        const response = await fetch(`${API_BASE_URL}/api/deals/${dealId}/export`);
        return handleResponse<ExportUrls>(response);
    },

    /**
     * Get full URL for CSV download
     */
    getCsvDownloadUrl(dealId: string): string {
        return `${API_BASE_URL}/api/deals/${dealId}/export/csv`;
    },

    /**
     * Get full URL for PDF download
     */
    getPdfDownloadUrl(dealId: string): string {
        return `${API_BASE_URL}/api/deals/${dealId}/export/pdf`;
    }
};

export { ApiError };
export default api;
