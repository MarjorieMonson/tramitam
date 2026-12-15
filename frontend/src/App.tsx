import { useEffect, useState } from 'react';
import { fetchProcedures } from './api/client';
import styles from './App.module.css';
import { Chatbot } from './components/Chatbot';
import { Header } from './components/Header';
import type { View } from './components/Header';
import { AppointmentsPage } from './pages/AppointmentsPage';
import { MetricsPage } from './pages/MetricsPage';
import { RequestsPage } from './pages/RequestsPage';
import type { Procedure } from './types/appointments';

export function App() {
  const [view, setView] = useState<View>('citas');
  const [procedures, setProcedures] = useState<Procedure[]>([]);
  // Trámite reconocido por el chatbot para precargar solicitudes o citas.
  const [procedureHint, setProcedureHint] = useState<string>('');

  useEffect(() => {
    let active = true;
    fetchProcedures()
      .then((list) => {
        if (active) {
          setProcedures(list);
        }
      })
      .catch(() => {
        // Cada vista maneja también su propio estado de carga/error.
      });
    return () => {
      active = false;
    };
  }, []);

  function navigateTo(next: View, procedureId = '') {
    setProcedureHint(procedureId);
    setView(next);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  return (
    <div className={styles.page}>
      <Header activeView={view} onNavigate={(next) => navigateTo(next)} />

      <main className={styles.main}>
        {/* El chatbot permanece montado para conservar la conversación al cambiar de pestaña. */}
        <div hidden={view !== 'chatbot'}>
          <Chatbot
            procedures={procedures}
            onScheduleAppointment={(procedureId) => navigateTo('citas', procedureId)}
            onCreateRequest={(procedureId) => navigateTo('requests', procedureId)}
          />
        </div>

        {view === 'citas' && (
          <AppointmentsPage key={procedureHint} initialProcedureId={procedureHint} />
        )}
        {view === 'requests' && (
          <RequestsPage key={procedureHint} initialProcedureId={procedureHint} />
        )}
        {view === 'metrics' && <MetricsPage />}
      </main>
    </div>
  );
}

export default App;
