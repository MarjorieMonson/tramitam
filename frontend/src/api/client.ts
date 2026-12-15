import type {
  Appointment,
  AppointmentCreatePayload,
  AvailabilityResponse,
  ClassBlock,
  ClassBlockInput,
  Procedure,
} from '../types/appointments';
import type { ChatResponse, ChatTopic } from '../types/chatbot';

const STUDENT_ID = 'demo-itam';

export async function requestJson<T>(url: string, init?: RequestInit): Promise<T> {
  const response = await fetch(url, {
    headers: {
      'Content-Type': 'application/json',
      ...init?.headers,
    },
    ...init,
  });

  if (!response.ok) {
    let detail = 'Ocurrió un error al comunicarse con el servidor.';
    try {
      const body = (await response.json()) as { detail?: string };
      if (body.detail) {
        detail = body.detail;
      }
    } catch {
      // Keep generic Spanish fallback when response has no JSON body.
    }
    throw new Error(detail);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return (await response.json()) as T;
}

export function fetchProcedures(): Promise<Procedure[]> {
  return requestJson<Procedure[]>('/api/procedures');
}

export function fetchSchedule(): Promise<ClassBlock[]> {
  return requestJson<ClassBlock[]>(`/api/schedule?student_id=${encodeURIComponent(STUDENT_ID)}`);
}

export function updateSchedule(classes: ClassBlockInput[]): Promise<ClassBlock[]> {
  return requestJson<ClassBlock[]>(`/api/schedule?student_id=${encodeURIComponent(STUDENT_ID)}`, {
    method: 'PUT',
    body: JSON.stringify({ classes }),
  });
}

export function fetchAvailability(
  procedureId: string,
  date: string,
): Promise<AvailabilityResponse> {
  const params = new URLSearchParams({
    procedure_id: procedureId,
    date,
    student_id: STUDENT_ID,
  });
  return requestJson<AvailabilityResponse>(`/api/appointments/availability?${params.toString()}`);
}

export function fetchAppointments(): Promise<Appointment[]> {
  return requestJson<Appointment[]>(`/api/appointments?student_id=${encodeURIComponent(STUDENT_ID)}`);
}

export function createAppointment(
  payload: Omit<AppointmentCreatePayload, 'student_id'>,
): Promise<Appointment> {
  return requestJson<Appointment>('/api/appointments', {
    method: 'POST',
    body: JSON.stringify({
      ...payload,
      student_id: STUDENT_ID,
    }),
  });
}

export function cancelAppointment(appointmentId: number): Promise<void> {
  return requestJson<void>(
    `/api/appointments/${appointmentId}?student_id=${encodeURIComponent(STUDENT_ID)}`,
    { method: 'DELETE' },
  );
}

export function sendChatMessage(mensaje: string): Promise<ChatResponse> {
  return requestJson<ChatResponse>('/api/chat', {
    method: 'POST',
    body: JSON.stringify({ mensaje }),
  });
}

export function fetchChatTopics(): Promise<ChatTopic[]> {
  return requestJson<ChatTopic[]>('/api/chat/topics');
}
