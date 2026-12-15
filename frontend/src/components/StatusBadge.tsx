import type { RequestStatus } from '../types/requests';
import { STATUS_LABELS } from '../types/requests';
import styles from './StatusBadge.module.css';

const TONE: Record<RequestStatus, string> = {
  recibida: styles.info,
  en_revision: styles.info,
  requiere_informacion: styles.warn,
  en_proceso: styles.progress,
  resuelta: styles.ok,
  cerrada: styles.neutral,
  rechazada: styles.bad,
  cancelada: styles.neutral,
};

export function StatusBadge({ status }: { status: RequestStatus }) {
  return <span className={`${styles.badge} ${TONE[status]}`}>{STATUS_LABELS[status]}</span>;
}
