import type { Metrics, RequestCreatePayload, RequestStatus, ServiceRequest } from '../types/requests';
import { requestJson } from './client';

export const STUDENT_ID = 'demo-itam';

export function createRequest(payload: Omit<RequestCreatePayload, 'student_id'>): Promise<ServiceRequest> {
  return requestJson<ServiceRequest>('/api/requests', {
    method: 'POST',
    body: JSON.stringify({ ...payload, student_id: STUDENT_ID }),
  });
}

export function fetchRequests(): Promise<ServiceRequest[]> {
  return requestJson<ServiceRequest[]>(`/api/requests?student_id=${encodeURIComponent(STUDENT_ID)}`);
}

export function fetchRequestByFolio(folio: string): Promise<ServiceRequest> {
  return requestJson<ServiceRequest>(`/api/requests/${encodeURIComponent(folio.trim())}`);
}

export function changeRequestStatus(
  folio: string,
  status: RequestStatus,
  comment: string,
): Promise<ServiceRequest> {
  return requestJson<ServiceRequest>(`/api/requests/${encodeURIComponent(folio)}/status`, {
    method: 'PATCH',
    body: JSON.stringify({ status, comment }),
  });
}

export function fetchMetrics(): Promise<Metrics> {
  return requestJson<Metrics>('/api/metrics');
}
