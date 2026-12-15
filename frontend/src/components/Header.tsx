import styles from './Header.module.css';

export type View = 'citas' | 'chatbot';

interface HeaderProps {
  activeView: View;
  onNavigate: (view: View) => void;
}

export function Header({ activeView, onNavigate }: HeaderProps) {
  return (
    <header className={styles.header}>
      <div className={styles.inner}>
        <div className={styles.brand}>
          <div className={styles.emblem} aria-hidden="true">
            T
          </div>
          <div>
            <div className={styles.titleRow}>
              <h1 className={styles.title}>TrámITAM</h1>
              <span className={styles.campusBadge}>ITAM · Río Hondo</span>
            </div>
            <p className={styles.subtitle}>
              Portal de trámites escolares y citas sin empalmes con tu horario
            </p>
          </div>
        </div>

        <nav className={styles.nav} aria-label="Navegación principal">
          <button
            type="button"
            className={`${styles.navItem} ${styles.navButton} ${activeView === 'citas' ? styles.navActive : ''}`}
            aria-current={activeView === 'citas' ? 'page' : undefined}
            onClick={() => onNavigate('citas')}
          >
            Agendar cita
          </button>
          <button
            type="button"
            className={`${styles.navItem} ${styles.navButton} ${activeView === 'chatbot' ? styles.navActive : ''}`}
            aria-current={activeView === 'chatbot' ? 'page' : undefined}
            onClick={() => onNavigate('chatbot')}
          >
            Chatbot 24/7
          </button>
          <span className={styles.navItem} title="Disponible en la siguiente fase">
            Solicitudes <span className={styles.soonTag}>Pronto</span>
          </span>
        </nav>
      </div>
    </header>
  );
}
