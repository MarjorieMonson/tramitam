import { FormEvent, useState } from 'react';
import type { ClassBlock, ClassBlockInput } from '../types/appointments';
import styles from './SchedulePanel.module.css';

interface SchedulePanelProps {
  classes: ClassBlock[];
  saving: boolean;
  onSaveSchedule: (nextClasses: ClassBlockInput[]) => Promise<void>;
}

const DAY_LABELS = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes'];

export function SchedulePanel({ classes, saving, onSaveSchedule }: SchedulePanelProps) {
  const [showForm, setShowForm] = useState(false);
  const [courseName, setCourseName] = useState('');
  const [dayOfWeek, setDayOfWeek] = useState(0);
  const [startTime, setStartTime] = useState('14:00');
  const [endTime, setEndTime] = useState('15:30');
  const [formError, setFormError] = useState<string | null>(null);

  async function handleAddClass(event: FormEvent) {
    event.preventDefault();
    setFormError(null);

    if (courseName.trim().length < 2) {
      setFormError('Escribe el nombre de la materia.');
      return;
    }
    if (startTime >= endTime) {
      setFormError('La hora de fin debe ser posterior a la de inicio.');
      return;
    }

    const nextClasses: ClassBlockInput[] = [
      ...classes.map((item) => ({
        course_name: item.course_name,
        day_of_week: item.day_of_week,
        start_time: item.start_time,
        end_time: item.end_time,
      })),
      {
        course_name: courseName.trim(),
        day_of_week: dayOfWeek,
        start_time: startTime,
        end_time: endTime,
      },
    ];

    await onSaveSchedule(nextClasses);
    setCourseName('');
    setShowForm(false);
  }

  async function handleRemoveClass(idToRemove: number) {
    const nextClasses: ClassBlockInput[] = classes
      .filter((item) => item.id !== idToRemove)
      .map((item) => ({
        course_name: item.course_name,
        day_of_week: item.day_of_week,
        start_time: item.start_time,
        end_time: item.end_time,
      }));
    await onSaveSchedule(nextClasses);
  }

  return (
    <section className={styles.card} aria-labelledby="schedule-heading">
      <div className={styles.header}>
        <div>
          <h2 id="schedule-heading" className={styles.heading}>
            Mi horario de clases
          </h2>
          <p className={styles.subheading}>
            Usado para evitar empalmes al agendar tu cita.
          </p>
        </div>

        <button
          type="button"
          onClick={() => setShowForm((prev) => !prev)}
          className={styles.toggleButton}
        >
          {showForm ? 'Cerrar' : '+ Agregar clase'}
        </button>
      </div>

      {showForm && (
        <form onSubmit={handleAddClass} className={styles.addForm}>
          <label className={styles.field}>
            <span className={styles.label}>Materia</span>
            <input
              type="text"
              value={courseName}
              onChange={(event) => setCourseName(event.target.value)}
              placeholder="Ej. Algoritmos"
              maxLength={80}
              className={styles.input}
            />
          </label>

          <div className={styles.row3}>
            <label className={styles.field}>
              <span className={styles.label}>Día</span>
              <select
                value={dayOfWeek}
                onChange={(event) => setDayOfWeek(Number(event.target.value))}
                className={styles.input}
              >
                {DAY_LABELS.map((label, index) => (
                  <option key={label} value={index}>
                    {label}
                  </option>
                ))}
              </select>
            </label>

            <label className={styles.field}>
              <span className={styles.label}>Inicio</span>
              <input
                type="time"
                value={startTime}
                onChange={(event) => setStartTime(event.target.value)}
                className={styles.input}
              />
            </label>

            <label className={styles.field}>
              <span className={styles.label}>Fin</span>
              <input
                type="time"
                value={endTime}
                onChange={(event) => setEndTime(event.target.value)}
                className={styles.input}
              />
            </label>
          </div>

          {formError && <p className={styles.error}>{formError}</p>}

          <button type="submit" disabled={saving} className={styles.saveButton}>
            {saving ? 'Guardando...' : 'Guardar en horario'}
          </button>
        </form>
      )}

      {classes.length === 0 ? (
        <div className={styles.empty}>Sin materias cargadas en el semestre.</div>
      ) : (
        <ul className={styles.list}>
          {classes.map((cls) => (
            <li key={cls.id} className={styles.item}>
              <div className={styles.itemInfo}>
                <span className={styles.dayBadge}>{DAY_LABELS[cls.day_of_week]}</span>
                <div className={styles.textBlock}>
                  <span className={styles.course}>{cls.course_name}</span>
                  <span className={styles.time}>
                    {cls.start_time} – {cls.end_time}
                  </span>
                </div>
              </div>
              <button
                type="button"
                disabled={saving}
                onClick={() => handleRemoveClass(cls.id)}
                className={styles.removeButton}
                aria-label={`Quitar ${cls.course_name}`}
                title="Quitar materia"
              >
                ×
              </button>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
