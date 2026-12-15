import type { Appointment } from '../types/appointments';
import styles from './AppointmentsList.module.css';

interface AppointmentsListProps {
  appointments: Appointment[];
  cancelingId: number | null;
  onCancel: (appointmentId: number) => Promise<void>;
}

export function AppointmentsList({
  appointments,
  cancelingId,
  onCancel,
}: AppointmentsListProps) {
  return (
    <section className={styles.card} aria-labelledby="my-appointments-heading">
      <div className={styles.header}>
        <div>
          <h2 id="my-appointments-heading" className={styles.heading}>
            Mis citas agendadas
          </h2>
          <p className={styles.subheading}>
            {appointments.length === 0
              ? 'Aún no tienes citas registradas.'
              : `${appointments.length} cita${appointments.length === 1 ? '' : 's'} confirmada${appointments.length === 1 ? '' : 's'}`}
          </p>
        </div>
      </div>

      {appointments.length === 0 ? (
        <div className={styles.empty}>
          Selecciona un horario disponible para generar tu primer folio de cita.
        </div>
      ) : (
        <ul className={styles.list}>
          {appointments.map((appt) => (
            <li key={appt.id} className={styles.item}>
              <div className={styles.itemTop}>
                <span className={styles.folio}>{appt.folio}</span>
                <span className={styles.datetime}>
                  {appt.appointment_date} · {appt.start_time}–{appt.end_time}
                </span>
              </div>
              <p className={styles.procedure}>{appt.procedure_name}</p>
              <p className={styles.meta}>
                {appt.department} · {appt.location}
              </p>
              {appt.notes && <p className={styles.notes}>“{appt.notes}”</p>}
              <div className={styles.actions}>
                <button
                  type="button"
                  disabled={cancelingId === appt.id}
                  onClick={() => onCancel(appt.id)}
                  className={styles.cancelButton}
                >
                  {cancelingId === appt.id ? 'Cancelando...' : 'Cancelar cita'}
                </button>
              </div>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
