import styles from './Header.module.css';

export type View = 'citas' | 'chatbot' | 'requests' | 'metrics';

const TABS: { id: View; label: string }[] = [
  { id: 'citas', label: 'Agendar cita' },
  { id: 'chatbot', label: 'Chatbot 24/7' },
  { id: 'requests', label: 'Solicitudes' },
  { id: 'metrics', label: 'Métricas' },
];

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
          {TABS.map((tab) => (
            <button
              key={tab.id}
              type="button"
              className={`${styles.navItem} ${styles.navButton} ${activeView === tab.id ? styles.navActive : ''}`}
              aria-current={activeView === tab.id ? 'page' : undefined}
              onClick={() => onNavigate(tab.id)}
            >
              {tab.label}
            </button>
          ))}
        </nav>
      </div>
    </header>
  );
}
