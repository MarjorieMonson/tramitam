import { useCallback, useEffect, useState } from 'react';
import {
  cancelAppointment,
  createAppointment,
  fetchAppointments,
  fetchAvailability,
  fetchProcedures,
  fetchSchedule,
  updateSchedule,
} from './api/client';
import styles from './App.module.css';
import { AppointmentBooking } from './components/AppointmentBooking';
import { AppointmentsList } from './components/AppointmentsList';
import { Chatbot } from './components/Chatbot';
import { Header } from './components/Header';
import type { View } from './components/Header';
import { SchedulePanel } from './components/SchedulePanel';
import type {
  Appointment,
  AvailabilityResponse,
  ClassBlock,
  ClassBlockInput,
  Procedure,
} from './types/appointments';

function getNextBusinessDayIso(): string {
  const cursor = new Date();
  while (cursor.getDay() === 0 || cursor.getDay() === 6) {
    cursor.setDate(cursor.getDate() + 1);
  }
  const year = cursor.getFullYear();
  const month = String(cursor.getMonth() + 1).padStart(2, '0');
  const day = String(cursor.getDate()).padStart(2, '0');
  return `${year}-${month}-${day}`;
}

export function App() {
  const [view, setView] = useState<View>('citas');
  const [procedures, setProcedures] = useState<Procedure[]>([]);
  const [selectedProcedureId, setSelectedProcedureId] = useState<string>('');
  const [selectedDate, setSelectedDate] = useState<string>(getNextBusinessDayIso);
  const [availability, setAvailability] = useState<AvailabilityResponse | null>(null);
  const [classes, setClasses] = useState<ClassBlock[]>([]);
  const [appointments, setAppointments] = useState<Appointment[]>([]);

  const [loadingInitial, setLoadingInitial] = useState<boolean>(true);
  const [loadingAvailability, setLoadingAvailability] = useState<boolean>(false);
  const [submitting, setSubmitting] = useState<boolean>(false);
  const [savingSchedule, setSavingSchedule] = useState<boolean>(false);
  const [cancelingId, setCancelingId] = useState<number | null>(null);

  const [lastBooked, setLastBooked] = useState<Appointment | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const loadAvailability = useCallback(async (procedureId: string, date: string) => {
    if (!procedureId || !date) {
      return;
    }
    setLoadingAvailability(true);
    try {
      const data = await fetchAvailability(procedureId, date);
      setAvailability(data);
    } catch (err) {
      setErrorMessage(
        err instanceof Error ? err.message : 'No se pudo consultar la disponibilidad.',
      );
    } finally {
      setLoadingAvailability(false);
    }
  }, []);

  useEffect(() => {
    let active = true;

    async function bootstrap() {
      try {
        const [procList, classList, apptList] = await Promise.all([
          fetchProcedures(),
          fetchSchedule(),
          fetchAppointments(),
        ]);

        if (!active) {
          return;
        }
        setProcedures(procList);
        setClasses(classList);
        setAppointments(apptList);
        if (procList.length > 0) {
          setSelectedProcedureId(procList[0].id);
        }
      } catch (err) {
        if (active) {
          setErrorMessage(
            err instanceof Error
              ? err.message
              : 'No se pudo conectar con el servidor de TrámITAM.',
          );
        }
      } finally {
        if (active) {
          setLoadingInitial(false);
        }
      }
    }

    bootstrap();
    return () => {
      active = false;
    };
  }, []);

  useEffect(() => {
    if (selectedProcedureId && selectedDate) {
      void loadAvailability(selectedProcedureId, selectedDate);
    }
  }, [selectedProcedureId, selectedDate, loadAvailability]);

  async function handleBook(payload: {
    student_name: string;
    procedure_id: string;
    appointment_date: string;
    start_time: string;
    notes: string;
  }): Promise<boolean> {
    setSubmitting(true);
    setErrorMessage(null);
    try {
      const created = await createAppointment(payload);
      setLastBooked(created);
      const updatedAppointments = await fetchAppointments();
      setAppointments(updatedAppointments);
      await loadAvailability(payload.procedure_id, payload.appointment_date);
      return true;
    } catch (err) {
      setErrorMessage(err instanceof Error ? err.message : 'No se pudo agendar la cita.');
      return false;
    } finally {
      setSubmitting(false);
    }
  }

  async function handleCancelAppointment(appointmentId: number) {
    setCancelingId(appointmentId);
    setErrorMessage(null);
    try {
      await cancelAppointment(appointmentId);
      setAppointments((prev) => prev.filter((item) => item.id !== appointmentId));
      if (lastBooked?.id === appointmentId) {
        setLastBooked(null);
      }
      if (selectedProcedureId) {
        await loadAvailability(selectedProcedureId, selectedDate);
      }
    } catch (err) {
      setErrorMessage(err instanceof Error ? err.message : 'No se pudo cancelar la cita.');
    } finally {
      setCancelingId(null);
    }
  }

  async function handleSaveSchedule(nextClasses: ClassBlockInput[]) {
    setSavingSchedule(true);
    setErrorMessage(null);
    try {
      const saved = await updateSchedule(nextClasses);
      setClasses(saved);
      if (selectedProcedureId) {
        await loadAvailability(selectedProcedureId, selectedDate);
      }
    } catch (err) {
      setErrorMessage(err instanceof Error ? err.message : 'No se pudo actualizar el horario.');
    } finally {
      setSavingSchedule(false);
    }
  }

  function handleScheduleFromChat(procedureId: string) {
    if (procedures.some((proc) => proc.id === procedureId)) {
      setSelectedProcedureId(procedureId);
    }
    setView('citas');
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  return (
    <div className={styles.page}>
      <Header activeView={view} onNavigate={setView} />

      <main className={styles.main}>
        {/* Las dos vistas se quedan montadas para no perder la conversación al cambiar de pestaña. */}
        <div hidden={view !== 'chatbot'}>
          <Chatbot procedures={procedures} onScheduleAppointment={handleScheduleFromChat} />
        </div>

        <div hidden={view !== 'citas'}>
          {loadingInitial ? (
            <div className={styles.loadingState}>Cargando trámites y horario escolar...</div>
          ) : (
            <div className={styles.grid}>
              <AppointmentBooking
                procedures={procedures}
                selectedProcedureId={selectedProcedureId}
                selectedDate={selectedDate}
                availability={availability}
                loadingAvailability={loadingAvailability}
                submitting={submitting}
                lastBooked={lastBooked}
                errorMessage={errorMessage}
                onSelectProcedure={setSelectedProcedureId}
                onSelectDate={setSelectedDate}
                onBook={handleBook}
              />

              <aside className={styles.sidebar} aria-label="Resumen de citas y horario">
                <AppointmentsList
                  appointments={appointments}
                  cancelingId={cancelingId}
                  onCancel={handleCancelAppointment}
                />
                <SchedulePanel
                  classes={classes}
                  saving={savingSchedule}
                  onSaveSchedule={handleSaveSchedule}
                />
              </aside>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}

export default App;
