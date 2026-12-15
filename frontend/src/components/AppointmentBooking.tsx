import { FormEvent, useEffect, useState } from 'react';
import type {
  Appointment,
  AvailabilityResponse,
  AvailabilitySlot,
  Procedure,
} from '../types/appointments';
import styles from './AppointmentBooking.module.css';

interface AppointmentBookingProps {
  procedures: Procedure[];
  selectedProcedureId: string;
  selectedDate: string;
  availability: AvailabilityResponse | null;
  loadingAvailability: boolean;
  submitting: boolean;
  lastBooked: Appointment | null;
  errorMessage: string | null;
  onSelectProcedure: (procedureId: string) => void;
  onSelectDate: (date: string) => void;
  onBook: (payload: {
    student_name: string;
    procedure_id: string;
    appointment_date: string;
    start_time: string;
    notes: string;
  }) => Promise<boolean>;
}

const WEEKDAY_NAMES = [
  'Domingo',
  'Lunes',
  'Martes',
  'Miércoles',
  'Jueves',
  'Viernes',
  'Sábado',
];

function formatHumanDate(isoDate: string): string {
  const parsed = new Date(`${isoDate}T12:00:00`);
  if (Number.isNaN(parsed.getTime())) {
    return isoDate;
  }
  const dayName = WEEKDAY_NAMES[parsed.getDay()];
  return `${dayName} ${parsed.toLocaleDateString('es-MX', {
    day: 'numeric',
    month: 'long',
    year: 'numeric',
  })}`;
}

export function AppointmentBooking({
  procedures,
  selectedProcedureId,
  selectedDate,
  availability,
  loadingAvailability,
  submitting,
  lastBooked,
  errorMessage,
  onSelectProcedure,
  onSelectDate,
  onBook,
}: AppointmentBookingProps) {
  const [selectedSlot, setSelectedSlot] = useState<string>('');
  const [studentName, setStudentName] = useState<string>('Sofía Mendoza');
  const [notes, setNotes] = useState<string>('');
  const [localError, setLocalError] = useState<string | null>(null);

  useEffect(() => {
    setSelectedSlot('');
  }, [selectedProcedureId, selectedDate, availability]);

  const activeProcedure = procedures.find((proc) => proc.id === selectedProcedureId) ?? null;

  const availableCount =
    availability?.slots.filter((slot) => slot.status === 'available').length ?? 0;
  const conflictCount =
    availability?.slots.filter((slot) => slot.status === 'class_conflict').length ?? 0;

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setLocalError(null);

    if (!selectedProcedureId) {
      setLocalError('Selecciona primero el trámite para tu cita.');
      return;
    }
    if (!selectedSlot) {
      setLocalError('Elige un horario disponible antes de confirmar.');
      return;
    }
    if (studentName.trim().length < 2) {
      setLocalError('Escribe tu nombre completo para registrar la cita.');
      return;
    }

    const ok = await onBook({
      student_name: studentName.trim(),
      procedure_id: selectedProcedureId,
      appointment_date: selectedDate,
      start_time: selectedSlot,
      notes: notes.trim(),
    });

    if (ok) {
      setSelectedSlot('');
      setNotes('');
    }
  }

  function renderSlotButton(slot: AvailabilitySlot) {
    const isSelected = selectedSlot === slot.start_time;
    const isAvailable = slot.status === 'available';

    let stateClass = styles.slotAvailable;
    if (slot.status === 'class_conflict') {
      stateClass = styles.slotConflict;
    } else if (slot.status === 'occupied') {
      stateClass = styles.slotOccupied;
    } else if (isSelected) {
      stateClass = styles.slotSelected;
    }

    return (
      <button
        key={slot.start_time}
        type="button"
        disabled={!isAvailable}
        onClick={() => setSelectedSlot(slot.start_time)}
        className={`${styles.slotButton} ${stateClass}`}
        aria-pressed={isSelected}
        title={slot.reason ?? `Disponible de ${slot.start_time} a ${slot.end_time}`}
      >
        <span className={styles.slotTime}>
          {slot.start_time} – {slot.end_time}
        </span>
        <span className={styles.slotMeta}>
          {slot.status === 'available' && (isSelected ? 'Seleccionado' : 'Disponible')}
          {slot.status === 'class_conflict' && (slot.conflict_course ?? 'Empalme con clase')}
          {slot.status === 'occupied' && 'Reservado'}
        </span>
      </button>
    );
  }

  const displayedError = localError ?? errorMessage;

  return (
    <section className={styles.card} aria-labelledby="booking-heading">
      <div className={styles.cardHeader}>
        <div>
          <span className={styles.eyebrow}>Atención presencial y ventanillas</span>
          <h2 id="booking-heading" className={styles.heading}>
            Agenda una cita escolar
          </h2>
          <p className={styles.description}>
            Cruzamos automáticamente tu horario de clases para mostrarte únicamente bloques libres.
          </p>
        </div>
      </div>

      {lastBooked && (
        <div className={styles.successBanner} role="status">
          <div className={styles.successHeader}>
            <strong>Cita confirmada · Folio {lastBooked.folio}</strong>
            <span className={styles.successDate}>
              {formatHumanDate(lastBooked.appointment_date)} · {lastBooked.start_time}–
              {lastBooked.end_time}
            </span>
          </div>
          <p className={styles.successDetail}>
            {lastBooked.procedure_name} ({lastBooked.location})
          </p>
        </div>
      )}

      <form onSubmit={handleSubmit} className={styles.form}>
        <div className={styles.step}>
          <div className={styles.stepLabelRow}>
            <span className={styles.stepBadge}>1</span>
            <h3 className={styles.stepTitle}>Elige el trámite</h3>
          </div>

          <div className={styles.procedureGrid}>
            {procedures.map((proc) => {
              const active = proc.id === selectedProcedureId;
              return (
                <button
                  key={proc.id}
                  type="button"
                  onClick={() => onSelectProcedure(proc.id)}
                  className={`${styles.procedureCard} ${active ? styles.procedureActive : ''}`}
                  aria-pressed={active}
                >
                  <div className={styles.procedureTop}>
                    <span className={styles.procedureName}>{proc.name}</span>
                    <span className={styles.deptTag}>{proc.department}</span>
                  </div>
                  <p className={styles.procedureDesc}>{proc.description}</p>
                  <span className={styles.procedureLoc}>{proc.location}</span>
                </button>
              );
            })}
          </div>
        </div>

        <div className={styles.step}>
          <div className={styles.stepLabelRow}>
            <span className={styles.stepBadge}>2</span>
            <h3 className={styles.stepTitle}>Selecciona fecha y horario sin empalmes</h3>
          </div>

          <div className={styles.dateRow}>
            <label className={styles.dateField}>
              <span className={styles.fieldLabel}>Fecha de la cita</span>
              <input
                type="date"
                value={selectedDate}
                onChange={(event) => onSelectDate(event.target.value)}
                className={styles.input}
              />
            </label>

            <div className={styles.dateSummary}>
              <span className={styles.dateHuman}>{formatHumanDate(selectedDate)}</span>
              {availability?.is_business_day && (
                <span className={styles.counters}>
                  {availableCount} libres · {conflictCount} bloqueados por clase
                </span>
              )}
            </div>
          </div>

          <div className={styles.legend} aria-label="Código de colores de horarios">
            <span className={styles.legendItem}>
              <span className={`${styles.dot} ${styles.dotAvailable}`} /> Disponible
            </span>
            <span className={styles.legendItem}>
              <span className={`${styles.dot} ${styles.dotConflict}`} /> Empalme con clase
            </span>
            <span className={styles.legendItem}>
              <span className={`${styles.dot} ${styles.dotOccupied}`} /> Ocupado
            </span>
          </div>

          {loadingAvailability ? (
            <div className={styles.emptyBox}>Consultando horarios disponibles...</div>
          ) : availability && !availability.is_business_day ? (
            <div className={styles.emptyBox}>
              {availability.message ?? 'Selecciona un día hábil de lunes a viernes.'}
            </div>
          ) : availability && availability.slots.length > 0 ? (
            <div className={styles.slotsGrid}>{availability.slots.map(renderSlotButton)}</div>
          ) : (
            <div className={styles.emptyBox}>
              No se encontraron horarios para la fecha seleccionada.
            </div>
          )}
        </div>

        <div className={styles.step}>
          <div className={styles.stepLabelRow}>
            <span className={styles.stepBadge}>3</span>
            <h3 className={styles.stepTitle}>Confirma tus datos</h3>
          </div>

          <div className={styles.fieldsGrid}>
            <label className={styles.field}>
              <span className={styles.fieldLabel}>Nombre del alumno</span>
              <input
                type="text"
                value={studentName}
                onChange={(event) => setStudentName(event.target.value)}
                placeholder="Ej. Sofía Mendoza"
                maxLength={80}
                className={styles.input}
                required
              />
            </label>

            <label className={styles.field}>
              <span className={styles.fieldLabel}>Motivo o duda breve (opcional)</span>
              <input
                type="text"
                value={notes}
                onChange={(event) => setNotes(event.target.value)}
                placeholder="Ej. Ajuste de materia con clave MAT-14200"
                maxLength={300}
                className={styles.input}
              />
            </label>
          </div>

          {displayedError && (
            <div className={styles.errorBox} role="alert">
              {displayedError}
            </div>
          )}

          <div className={styles.submitBar}>
            <div className={styles.selectionHint}>
              {activeProcedure && selectedSlot ? (
                <span>
                  Reservarás <strong>{activeProcedure.name}</strong> a las{' '}
                  <strong>{selectedSlot} hrs</strong>
                </span>
              ) : (
                <span>Elige un horario verde disponible para habilitar el registro.</span>
              )}
            </div>

            <button
              type="submit"
              disabled={submitting || !selectedSlot || !activeProcedure}
              className={styles.primaryButton}
            >
              {submitting ? 'Agendando...' : 'Confirmar cita'}
            </button>
          </div>
        </div>
      </form>
    </section>
  );
}
