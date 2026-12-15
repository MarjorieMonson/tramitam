import { useEffect, useRef, useState } from 'react';
import type { FormEvent } from 'react';
import { fetchChatTopics, sendChatMessage } from '../api/client';
import type { Procedure } from '../types/appointments';
import type { ChatMessage, ChatTopic } from '../types/chatbot';
import styles from './Chatbot.module.css';

interface ChatbotProps {
  procedures: Procedure[];
  onScheduleAppointment: (procedureId: string) => void;
  onCreateRequest: (procedureId: string) => void;
}

const WELCOME: ChatMessage = {
  id: 0,
  role: 'bot',
  text:
    '¡Hola! Soy el asistente de trámites de TrámITAM. Pregúntame por constancias, kárdex, bajas, ' +
    'servicio social, titulación, intercambio, pagos o credencial.',
};

const EXAMPLES = [
  '¿Cómo doy de baja una materia?',
  'Necesito una constancia para mi visa',
  '¿Cuántas horas de servicio social debo hacer?',
];

export function Chatbot({
  procedures,
  onScheduleAppointment,
  onCreateRequest,
}: ChatbotProps) {
  const [messages, setMessages] = useState<ChatMessage[]>([WELCOME]);
  const [draft, setDraft] = useState<string>('');
  const [sending, setSending] = useState<boolean>(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [topics, setTopics] = useState<ChatTopic[]>([]);
  const nextId = useRef<number>(1);
  const listRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    let active = true;
    fetchChatTopics()
      .then((data) => {
        if (active) {
          setTopics(data);
        }
      })
      .catch(() => {
        // Los temas son opcionales: si fallan, el chat sigue funcionando.
      });
    return () => {
      active = false;
    };
  }, []);

  useEffect(() => {
    const list = listRef.current;
    if (list) {
      list.scrollTop = list.scrollHeight;
    }
  }, [messages, sending]);

  function addMessage(message: Omit<ChatMessage, 'id'>) {
    const id = nextId.current;
    nextId.current += 1;
    setMessages((prev) => [...prev, { ...message, id }]);
  }

  async function ask(question: string) {
    const text = question.trim();
    if (text.length < 2 || sending) {
      return;
    }
    setErrorMessage(null);
    setDraft('');
    addMessage({ role: 'user', text });
    setSending(true);
    try {
      const response = await sendChatMessage(text);
      addMessage({ role: 'bot', text: response.respuesta, response });
    } catch (err) {
      setErrorMessage(
        err instanceof Error ? err.message : 'No se pudo contactar al asistente. Intenta de nuevo.',
      );
    } finally {
      setSending(false);
    }
  }

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    void ask(draft);
  }

  function procedureName(procedureId: string): string {
    return procedures.find((proc) => proc.id === procedureId)?.name ?? 'Servicios Escolares';
  }

  return (
    <div className={styles.layout}>
      <section className={styles.card} aria-labelledby="chat-heading">
        <div className={styles.cardHeader}>
          <span className={styles.eyebrow}>Asistente 24/7</span>
          <h2 id="chat-heading" className={styles.heading}>
            Resuelve tus dudas de trámites
          </h2>
          <p className={styles.description}>
            Escribe tu pregunta como se la harías a Servicios Escolares. Si necesitas ir en persona,
            te llevo directo a agendar tu cita sin empalmes.
          </p>
        </div>

        <div
          ref={listRef}
          className={styles.messages}
          role="log"
          aria-live="polite"
          aria-label="Conversación con el asistente"
        >
          {messages.map((message) => (
            <div
              key={message.id}
              className={`${styles.bubble} ${message.role === 'user' ? styles.user : styles.bot}`}
            >
              <p className={styles.bubbleText}>{message.text}</p>
              {message.response && (
                <div className={styles.bubbleFooter}>
                  {message.response.tramite && (
                    <span className={styles.topicTag}>{message.response.tramite}</span>
                  )}
                  <button
                    type="button"
                    className={styles.actionButton}
                    onClick={() => onCreateRequest(message.response!.procedure_id)}
                  >
                    Crear solicitud
                  </button>
                  <button
                    type="button"
                    className={styles.actionButton}
                    onClick={() => onScheduleAppointment(message.response!.procedure_id)}
                  >
                    Agendar cita · {procedureName(message.response.procedure_id)}
                  </button>
                </div>
              )}
            </div>
          ))}
          {sending && (
            <div className={`${styles.bubble} ${styles.bot} ${styles.typing}`} aria-label="Escribiendo">
              <span />
              <span />
              <span />
            </div>
          )}
        </div>

        {errorMessage && (
          <div className={styles.errorBox} role="alert">
            {errorMessage}
          </div>
        )}

        {messages.length === 1 && (
          <div className={styles.examples} aria-label="Preguntas de ejemplo">
            {EXAMPLES.map((example) => (
              <button
                key={example}
                type="button"
                className={styles.exampleChip}
                onClick={() => void ask(example)}
              >
                {example}
              </button>
            ))}
          </div>
        )}

        <form className={styles.composer} onSubmit={handleSubmit}>
          <label htmlFor="chat-input" className={styles.srOnly}>
            Escribe tu pregunta
          </label>
          <input
            id="chat-input"
            className={styles.input}
            value={draft}
            onChange={(event) => setDraft(event.target.value)}
            placeholder="Ej. ¿Qué necesito para tramitar mi kárdex?"
            maxLength={500}
            autoComplete="off"
            disabled={sending}
          />
          <button
            type="submit"
            className={styles.primaryButton}
            disabled={sending || draft.trim().length < 2}
          >
            {sending ? 'Enviando…' : 'Enviar'}
          </button>
        </form>
      </section>

      <aside className={styles.sidebar} aria-label="Trámites que conoce el asistente">
        <section className={styles.card}>
          <h3 className={styles.sideTitle}>Trámites que conozco</h3>
          {topics.length === 0 ? (
            <p className={styles.emptyBox}>Cargando trámites…</p>
          ) : (
            <ul className={styles.topicList}>
              {topics.map((topic) => (
                <li key={topic.id}>
                  <button
                    type="button"
                    className={styles.topicButton}
                    onClick={() => void ask(`¿Cómo hago el trámite de ${topic.tramite.toLowerCase()}?`)}
                    disabled={sending}
                  >
                    {topic.tramite}
                  </button>
                </li>
              ))}
            </ul>
          )}
        </section>

        <section className={styles.card}>
          <h3 className={styles.sideTitle}>¿Cómo funciona?</h3>
          <ol className={styles.steps}>
            <li>Busco tu trámite en la base de conocimiento del ITAM.</li>
            <li>Te respondo con requisitos y pasos (con IA si está activada).</li>
            <li>Si hace falta ir en persona, agendas tu cita en un clic.</li>
          </ol>
        </section>
      </aside>
    </div>
  );
}
