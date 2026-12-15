/** Tipos alineados con ChatIn / ChatOut / ChatTopicOut de app/schemas.py. */

export interface ChatResponse {
  respuesta: string;
  tramite_id: string | null;
  tramite: string | null;
  sugerir_solicitud: boolean;
  sugerir_cita: boolean;
  procedure_id: string;
  modo: 'base' | 'ia';
  score: number;
}

export interface ChatTopic {
  id: string;
  tramite: string;
}

export interface ChatMessage {
  id: number;
  role: 'user' | 'bot';
  text: string;
  /** Solo en mensajes del bot que vienen de la API (no en el saludo ni en errores). */
  response?: ChatResponse;
}
