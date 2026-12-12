export default function PortalHeader() {
  return (
    <header className="topbar" aria-label="Workspace controls">
      <div className="header-actions">
        <button className="btn btn-sm" type="button">EN / العربية</button>
        <button className="btn btn-sm notification-button" type="button" aria-label="Notifications">
          <svg aria-hidden="true" viewBox="0 0 24 24" fill="none">
            <path d="M18 8a6 6 0 0 0-12 0c0 7-3 7-3 9h18c0-2-3-2-3-9M10 21h4" />
          </svg>
        </button>
      </div>
    </header>
  );
}
