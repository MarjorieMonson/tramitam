export interface Procedure {
  id: string;
  name: string;
  department: string;
  description: string;
  duration_minutes: number;
  location: string;
}

export interface ClassBlockInput {
  course_name: string;
  day_of_week: number;
  start_time: string;
  end_time: string;
}

export interface ClassBlock extends ClassBlockInput {
  id: number;
  student_id: string;
}

export type SlotStatus = 'available' | 'class_conflict' | 'occupied';

export interface AvailabilitySlot {
  start_time: string;
  end_time: string;
  status: SlotStatus;
  reason: string | null;
  conflict_course: string | null;
}

export interface AvailabilityResponse {
  date: string;
  procedure_id: string;
  is_business_day: boolean;
  message: string | null;
  slots: AvailabilitySlot[];
}

export interface Appointment {
  id: number;
  folio: string;
  student_id: string;
  student_name: string;
  procedure_id: string;
  procedure_name: string;
  department: string;
  location: string;
  appointment_date: string;
  start_time: string;
  end_time: string;
  notes: string;
  status: string;
  created_at: string;
}

export interface AppointmentCreatePayload {
  student_id: string;
  student_name: string;
  procedure_id: string;
  appointment_date: string;
  start_time: string;
  notes: string;
}
