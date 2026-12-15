export type RequestStatus =
  | 'recibida'
  | 'en_revision'
  | 'requiere_informacion'
  | 'en_proceso'
  | 'resuelta'
  | 'cerrada'
  | 'rechazada'
  | 'cancelada';

export interface RequestEvent {
  from_status: string | null;
  to_status: string;
  comment: string;
  created_at: string;
}

export interface ServiceRequest {
  id: number;
  folio: string;
  student_id: string;
  student_name: string;
  procedure_id: string;
  procedure_name: string;
  department: string;
  subject: string;
  description: string;
  status: RequestStatus;
  allowed_transitions: RequestStatus[];
  is_final: boolean;
  created_at: string;
  updated_at: string;
  history: RequestEvent[];
}

export interface RequestCreatePayload {
  student_id: string;
  student_name: string;
  procedure_id: string;
  subject: string;
  description: string;
}

export interface CountItem {
  key: string;
  label: string;
  count: number;
}

export interface Metrics {
  total_requests: number;
  open_requests: number;
  resolved_requests: number;
  resolution_rate: number;
  total_appointments: number;
  by_status: CountItem[];
  by_procedure: CountItem[];
}

export const STATUS_LABELS: Record<RequestStatus, string> = {
  recibida: 'Recibida',
  en_revision: 'En revisión',
  requiere_informacion: 'Requiere información',
  en_proceso: 'En proceso',
  resuelta: 'Resuelta',
  cerrada: 'Cerrada',
  rechazada: 'Rechazada',
  cancelada: 'Cancelada',
};
