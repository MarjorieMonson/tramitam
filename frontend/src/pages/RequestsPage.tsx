import { useCallback, useEffect, useState } from 'react';
import { changeRequestStatus, createRequest, fetchRequestByFolio, fetchRequests } from '../api/requests';
import { fetchProcedures } from '../api/client';
import styles from '../App.module.css';
import { RequestForm } from '../components/RequestForm';
import { RequestTracker } from '../components/RequestTracker';
import type { Procedure } from '../types/appointments';
import type { RequestStatus, ServiceRequest } from '../types/requests';

interface RequestsPageProps {
  initialProcedureId?: string;
}

export function RequestsPage({ initialProcedureId = '' }: RequestsPageProps) {
  const [procedures, setProcedures] = useState<Procedure[]>([]);
  const [requests, setRequests] = useState<ServiceRequest[]>([]);
  const [selected, setSelected] = useState<ServiceRequest | null>(null);
  const [lastCreated, setLastCreated] = useState<ServiceRequest | null>(null);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [updating, setUpdating] = useState(false);
  const [formError, setFormError] = useState<string | null>(null);
  const [trackerError, setTrackerError] = useState<string | null>(null);

  const reload = useCallback(async () => {
    const list = await fetchRequests();
    setRequests(list);
    return list;
  }, []);

  useEffect(() => {
    let active = true;
    async function bootstrap() {
      try {
        const [procList, reqList] = await Promise.all([fetchProcedures(), fetchRequests()]);
        if (active) {
          setProcedures(procList);
          setRequests(reqList);
        }
      } catch (err) {
        if (active) {
          setTrackerError(err instanceof Error ? err.message : 'No se pudo conectar con el servidor.');
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    }
    void bootstrap();
    return () => {
      active = false;
    };
  }, []);

  async function handleCreate(payload: {
    student_name: string;
    procedure_id: string;
    subject: string;
    description: string;
  }): Promise<boolean> {
    setSubmitting(true);
    setFormError(null);
    try {
      const created = await createRequest(payload);
      setLastCreated(created);
      setSelected(created);
      await reload();
      return true;
    } catch (err) {
      setFormError(err instanceof Error ? err.message : 'No se pudo registrar la solicitud.');
      return false;
    } finally {
      setSubmitting(false);
    }
  }

  async function handleLookup(folio: string) {
    setTrackerError(null);
    try {
      setSelected(await fetchRequestByFolio(folio));
    } catch (err) {
      setTrackerError(err instanceof Error ? err.message : 'No se pudo consultar el folio.');
    }
  }

  async function handleChangeStatus(folio: string, status: RequestStatus, comment: string): Promise<boolean> {
    setUpdating(true);
    setTrackerError(null);
    try {
      const updated = await changeRequestStatus(folio, status, comment);
      setSelected(updated);
      await reload();
      return true;
    } catch (err) {
      setTrackerError(err instanceof Error ? err.message : 'No se pudo actualizar el estado.');
      return false;
    } finally {
      setUpdating(false);
    }
  }

  return (
    <div className={styles.grid}>
      <RequestForm
        procedures={procedures}
        preselectedProcedureId={initialProcedureId}
        submitting={submitting}
        errorMessage={formError}
        lastCreated={lastCreated}
        onSubmit={handleCreate}
      />
      <aside className={styles.sidebar} aria-label="Seguimiento de solicitudes">
        <RequestTracker
          requests={requests}
          selected={selected}
          loading={loading}
          updating={updating}
          errorMessage={trackerError}
          onSelect={setSelected}
          onLookup={handleLookup}
          onChangeStatus={handleChangeStatus}
        />
      </aside>
    </div>
  );
}

export default RequestsPage;
