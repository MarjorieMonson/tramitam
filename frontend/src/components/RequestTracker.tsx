import { useState } from 'react';
import type { FormEvent } from 'react';
import type { RequestStatus, ServiceRequest } from '../types/requests';
import { STATUS_LABELS } from '../types/requests';
import { StatusBadge } from './StatusBadge';
import styles from './RequestTracker.module.css';

const MAIN_FLOW: RequestStatus[] = ['recibida', 'en_revision', 'en_proceso', 'resuelta', 'cerrada'];

function formatDate(iso: string): string {
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) {
    return iso;
  }
  return date.toLocaleString('es-MX', { dateStyle: 'medium', timeStyle: 'short' });
}

function progressIndex(status: RequestStatus): number {
  if (status === 'requiere_informacion') {
    return 1;
  }
  return MAIN_FLOW.indexOf(status);
}

interface RequestTrackerProps {
  requests: ServiceRequest[];
  selected: ServiceRequest | null;
  loading: boolean;
  updating: boolean;
  errorMessage: string | null;
  onSelect: (request: ServiceRequest) => void;
  onLookup: (folio: string) => Promise<void>;
  onChangeStatus: (folio: string, status: RequestStatus, comment: string) => Promise<boolean>;
}

export function RequestTracker({
  requests,
  selected,
  loading,
  updating,
  errorMessage,
  onSelect,
  onLookup,
  onChangeStatus,
}: RequestTrackerProps) {
  const [folioQuery, setFolioQuery] = useState('');
  const [nextStatus, setNextStatus] = useState<RequestStatus | ''>('');
  const [comment, setComment] = useState('');

  async function handleLookup(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (folioQuery.trim()) {
      await onLookup(folioQuery);
    }
  }

  async function handleStaffChange(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!selected || !nextStatus) {
      return;
    }
    const ok = await onChangeStatus(selected.folio, nextStatus, comment);
    if (ok) {
      setNextStatus('');
      setComment('');
    }
  }

  async function handleCancel() {
    if (selected) {
      await onChangeStatus(selected.folio, 'cancelada', 'Cancelada por el alumno.');
    }
  }

  const reached = selected ? progressIndex(selected.status) : -1;
  const offFlow = selected && ['rechazada', 'cancelada'].includes(selected.status);

  return (
    <section className={styles.card} aria-labelledby="tracker-heading">
      <div className={styles.cardHeader}>
        <span className={styles.eyebrow}>Seguimiento</span>
        <h2 id="tracker-heading" className={styles.heading}>
          Estado de tus solicitudes
        </h2>
      </div>

      <form className={styles.lookup} onSubmit={handleLookup}>
        <label className={styles.srOnly} htmlFor="folio-lookup">
          Buscar por folio
        </label>
        <input
          id="folio-lookup"
          className={styles.input}
          value={folioQuery}
          placeholder="Buscar por folio, ej. SOL-2026-0001"
          onChange={(event) => setFolioQuery(event.target.value)}
        />
        <button type="submit" className={styles.lookupButton}>
          Buscar
        </button>
      </form>

      {errorMessage && (
        <div className={styles.error} role="alert">
          {errorMessage}
        </div>
      )}

      {loading ? (
        <div className={styles.empty}>Cargando solicitudes…</div>
      ) : requests.length === 0 ? (
        <div className={styles.empty}>Aún no tienes solicitudes. Crea la primera con el formulario.</div>
      ) : (
        <ul className={styles.list}>
          {requests.map((req) => (
            <li key={req.id}>
              <button
                type="button"
                onClick={() => onSelect(req)}
                aria-pressed={selected?.folio === req.folio}
                className={`${styles.item} ${selected?.folio === req.folio ? styles.itemActive : ''}`}
              >
                <div className={styles.itemTop}>
                  <span className={styles.folio}>{req.folio}</span>
                  <StatusBadge status={req.status} />
                </div>
                <p className={styles.itemSubject}>{req.subject}</p>
                <p className={styles.meta}>{req.procedure_name}</p>
              </button>
            </li>
          ))}
        </ul>
      )}

      {selected && (
        <div className={styles.detail} aria-live="polite">
          <div className={styles.detailTop}>
            <div>
              <span className={styles.folio}>{selected.folio}</span>
              <h3 className={styles.detailTitle}>{selected.subject}</h3>
              <p className={styles.meta}>
                {selected.procedure_name} · {selected.department}
              </p>
            </div>
            <StatusBadge status={selected.status} />
          </div>

          {selected.description && <p className={styles.description}>“{selected.description}”</p>}

          <ol className={styles.stepper} aria-label="Avance de la solicitud">
            {MAIN_FLOW.map((step, index) => {
              const done = !offFlow && index <= reached;
              const current = !offFlow && index === reached;
              return (
                <li
                  key={step}
                  className={`${styles.step} ${done ? styles.stepDone : ''} ${current ? styles.stepCurrent : ''}`}
                  aria-current={current ? 'step' : undefined}
                >
                  <span className={styles.stepDot} aria-hidden="true" />
                  <span className={styles.stepLabel}>{STATUS_LABELS[step]}</span>
                </li>
              );
            })}
          </ol>
          {selected.status === 'requiere_informacion' && (
            <div className={styles.notice}>El personal necesita más información de tu parte para continuar.</div>
          )}
          {offFlow && (
            <div className={styles.noticeBad}>
              Esta solicitud quedó como {STATUS_LABELS[selected.status].toLowerCase()}.
            </div>
          )}

          <h4 className={styles.subTitle}>Historial</h4>
          <ul className={styles.timeline}>
            {[...selected.history].reverse().map((event, index) => (
              <li key={`${event.created_at}-${index}`} className={styles.timelineItem}>
                <span className={styles.timelineDate}>{formatDate(event.created_at)}</span>
                <span className={styles.timelineText}>
                  {STATUS_LABELS[event.to_status as RequestStatus] ?? event.to_status}
                  {event.comment ? ` — ${event.comment}` : ''}
                </span>
              </li>
            ))}
          </ul>

          {!selected.is_final && (
            <div className={styles.actions}>
              {selected.allowed_transitions.includes('cancelada') && (
                <button type="button" className={styles.cancelButton} disabled={updating} onClick={handleCancel}>
                  {updating ? 'Procesando…' : 'Cancelar solicitud'}
                </button>
              )}
              <details className={styles.staff}>
                <summary>Acciones del personal (demo)</summary>
                <form onSubmit={handleStaffChange} className={styles.staffForm}>
                  <label className={styles.field}>
                    <span className={styles.label}>Nuevo estado</span>
                    <select
                      className={styles.input}
                      value={nextStatus}
                      onChange={(event) => setNextStatus(event.target.value as RequestStatus | '')}
                    >
                      <option value="">Selecciona…</option>
                      {selected.allowed_transitions.map((status) => (
                        <option key={status} value={status}>
                          {STATUS_LABELS[status]}
                        </option>
                      ))}
                    </select>
                  </label>
                  <label className={styles.field}>
                    <span className={styles.label}>Comentario</span>
                    <input
                      className={styles.input}
                      value={comment}
                      maxLength={300}
                      onChange={(event) => setComment(event.target.value)}
                      placeholder="Ej. Documentos validados"
                    />
                  </label>
                  <button type="submit" className={styles.lookupButton} disabled={updating || !nextStatus}>
                    {updating ? 'Guardando…' : 'Actualizar estado'}
                  </button>
                </form>
              </details>
            </div>
          )}
        </div>
      )}
    </section>
  );
}
