import { useEffect, useState } from 'react';
import { fetchMetrics } from '../api/requests';
import { MetricsPanel } from '../components/MetricsPanel';
import type { Metrics } from '../types/requests';

export function MetricsPage() {
  const [metrics, setMetrics] = useState<Metrics | null>(null);
  const [loading, setLoading] = useState(true);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    fetchMetrics()
      .then((data) => active && setMetrics(data))
      .catch((err: unknown) => {
        if (active) {
          setErrorMessage(err instanceof Error ? err.message : 'No se pudieron cargar las métricas.');
        }
      })
      .finally(() => active && setLoading(false));
    return () => {
      active = false;
    };
  }, []);

  return <MetricsPanel metrics={metrics} loading={loading} errorMessage={errorMessage} />;
}

export default MetricsPage;
