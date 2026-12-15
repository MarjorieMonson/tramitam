import { useEffect, useState } from 'react';
import type { FormEvent } from 'react';
import type { Procedure } from '../types/appointments';
import type { ServiceRequest } from '../types/requests';
import styles from './RequestForm.module.css';

interface RequestFormProps {
  procedures: Procedure[];
  preselectedProcedureId: string;
  submitting: boolean;
  errorMessage: string | null;
  lastCreated: ServiceRequest | null;
  onSubmit: (payload: {
    student_name: string;
    procedure_id: string;
    subject: string;
    description: string;
  }) => Promise<boolean>;
}

export function RequestForm({
  procedures,
  preselectedProcedureId,
  submitting,
  errorMessage,
  lastCreated,
  onSubmit,
}: RequestFormProps) {
  const [studentName, setStudentName] = useState('');
  const [procedureId, setProcedureId] = useState(preselectedProcedureId);
  const [subject, setSubject] = useState('');
  const [description, setDescription] = useState('');
  const [touched, setTouched] = useState(false);

  useEffect(() => {
    if (preselectedProcedureId) {
      setProcedureId(preselectedProcedureId);
    } else if (!procedureId && procedures.length > 0) {
      setProcedureId(procedures[0].id);
    }
  }, [preselectedProcedureId, procedures, procedureId]);

  const selected = procedures.find((proc) => proc.id === procedureId);
  const nameError = studentName.trim().length < 2 ? 'Escribe tu nombre completo.' : null;
  const subjectError = subject.trim().length < 4 ? 'Describe brevemente tu solicitud (mín. 4 caracteres).' : null;
  const invalid = Boolean(nameError || subjectError || !procedureId);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setTouched(true);
    if (invalid) {
      return;
    }
    const ok = await onSubmit({
      student_name: studentName.trim(),
      procedure_id: procedureId,
      subject: subject.trim(),
      description: description.trim(),
    });
    if (ok) {
      setSubject('');
      setDescription('');
      setTouched(false);
    }
  }

  return (
    <section className={styles.card} aria-labelledby="request-form-heading">
      <div className={styles.cardHeader}>
        <span className={styles.eyebrow}>Nueva solicitud</span>
        <h2 id="request-form-heading" className={styles.heading}>
          Registra tu trámite
        </h2>
        <p className={styles.description}>Recibirás un folio para consultar el avance en cualquier momento.</p>
      </div>

      {lastCreated && (
        <div className={styles.success} role="status">
          <strong>Solicitud registrada.</strong> Tu folio es{' '}
          <span className={styles.folio}>{lastCreated.folio}</span>. Estado inicial: Recibida.
        </div>
      )}
      {errorMessage && (
        <div className={styles.error} role="alert">
          {errorMessage}
        </div>
      )}

      <form onSubmit={handleSubmit} className={styles.form} noValidate>
        <label className={styles.field}>
          <span className={styles.label}>Nombre completo</span>
          <input
            className={styles.input}
            value={studentName}
            maxLength={80}
            onChange={(event) => setStudentName(event.target.value)}
            aria-invalid={touched && Boolean(nameError)}
            placeholder="Ej. Ana Pérez López"
          />
          {touched && nameError && <span className={styles.fieldError}>{nameError}</span>}
        </label>

        <label className={styles.field}>
          <span className={styles.label}>Trámite</span>
          <select
            className={styles.input}
            value={procedureId}
            onChange={(event) => setProcedureId(event.target.value)}
          >
            {procedures.map((proc) => (
              <option key={proc.id} value={proc.id}>
                {proc.name}
              </option>
            ))}
          </select>
          {selected && (
            <span className={styles.hint}>
              {selected.department} · {selected.description}
            </span>
          )}
        </label>

        <label className={styles.field}>
          <span className={styles.label}>Asunto</span>
          <input
            className={styles.input}
            value={subject}
            maxLength={120}
            onChange={(event) => setSubject(event.target.value)}
            aria-invalid={touched && Boolean(subjectError)}
            placeholder="Ej. Constancia de estudios para beca"
          />
          {touched && subjectError && <span className={styles.fieldError}>{subjectError}</span>}
        </label>

        <label className={styles.field}>
          <span className={styles.label}>Detalles (opcional)</span>
          <textarea
            className={`${styles.input} ${styles.textarea}`}
            value={description}
            maxLength={1000}
            rows={4}
            onChange={(event) => setDescription(event.target.value)}
            placeholder="Cuéntanos lo necesario para atender tu solicitud."
          />
          <span className={styles.hint}>{description.length}/1000</span>
        </label>

        <button type="submit" className={styles.submit} disabled={submitting}>
          {submitting ? 'Enviando…' : 'Enviar solicitud'}
        </button>
      </form>
    </section>
  );
}
