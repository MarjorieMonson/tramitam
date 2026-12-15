import type { CountItem, Metrics } from '../types/requests';
import styles from './MetricsPanel.module.css';

function Bars({ items, title }: { items: CountItem[]; title: string }) {
  const max = Math.max(1, ...items.map((item) => item.count));
  return (
    <div className={styles.chart}>
      <h3 className={styles.chartTitle}>{title}</h3>
      <ul className={styles.bars}>
        {items.map((item) => (
          <li key={item.key} className={styles.barRow}>
            <span className={styles.barLabel}>{item.label}</span>
            <span className={styles.barTrack} aria-hidden="true">
              <span className={styles.barFill} style={{ width: `${(item.count / max) * 100}%` }} />
            </span>
            <span className={styles.barValue}>{item.count}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}

interface MetricsPanelProps {
  metrics: Metrics | null;
  loading: boolean;
  errorMessage: string | null;
}

export function MetricsPanel({ metrics, loading, errorMessage }: MetricsPanelProps) {
  if (loading) {
    return <div className={styles.state}>Calculando métricas…</div>;
  }
  if (errorMessage || !metrics) {
    return (
      <div className={`${styles.state} ${styles.stateError}`} role="alert">
        {errorMessage ?? 'No hay métricas disponibles.'}
      </div>
    );
  }

  const kpis = [
    { label: 'Solicitudes totales', value: metrics.total_requests },
    { label: 'Abiertas', value: metrics.open_requests },
    { label: 'Resueltas o cerradas', value: metrics.resolved_requests },
    { label: 'Tasa de resolución', value: `${Math.round(metrics.resolution_rate * 100)}%` },
    { label: 'Citas confirmadas', value: metrics.total_appointments },
  ];

  return (
    <section className={styles.wrapper} aria-labelledby="metrics-heading">
      <div>
        <span className={styles.eyebrow}>Panel del personal</span>
        <h2 id="metrics-heading" className={styles.heading}>
          Métricas de uso
        </h2>
      </div>

      <div className={styles.kpis}>
        {kpis.map((kpi) => (
          <div key={kpi.label} className={styles.kpi}>
            <span className={styles.kpiValue}>{kpi.value}</span>
            <span className={styles.kpiLabel}>{kpi.label}</span>
          </div>
        ))}
      </div>

      <div className={styles.charts}>
        <Bars title="Solicitudes por estado" items={metrics.by_status} />
        <Bars title="Solicitudes por trámite" items={metrics.by_procedure} />
      </div>
    </section>
  );
}
