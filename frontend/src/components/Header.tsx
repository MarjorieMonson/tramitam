import styles from './Header.module.css';

export function Header() {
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
          <span className={`${styles.navItem} ${styles.navActive}`}>
            Agendar cita
          </span>
          <span className={styles.navItem} title="Disponible en la siguiente fase">
            Chatbot 24/7 <span className={styles.soonTag}>Pronto</span>
          </span>
          <span className={styles.navItem} title="Disponible en la siguiente fase">
            Solicitudes <span className={styles.soonTag}>Pronto</span>
          </span>
        </nav>
      </div>
    </header>
  );
}
