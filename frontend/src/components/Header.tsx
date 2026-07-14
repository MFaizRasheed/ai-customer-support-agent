interface HeaderProps {
  apiStatus: 'online' | 'offline';
  onTicketsClick: () => void;
  showTickets: boolean;
}

export default function Header({ apiStatus, onTicketsClick, showTickets }: HeaderProps) {
  return (
    <header className="sticky top-0 z-50 bg-bg-secondary/80 backdrop-blur-md border-b border-border-color">
      <div className="max-w-6xl mx-auto px-4 md:px-8 h-16 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg bg-accent-gold flex items-center justify-center">
            <svg className="w-5 h-5 text-bg-primary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
            </svg>
          </div>
          <h1 className="font-display text-xl text-text-primary">AI Support</h1>
        </div>

        <div className="flex items-center gap-4">
          <button
            onClick={onTicketsClick}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-all duration-200 ${
              showTickets
                ? 'bg-accent-gold text-bg-primary'
                : 'text-text-secondary hover:text-text-primary hover:bg-bg-tertiary'
            }`}
          >
            Tickets
          </button>

          <div className="flex items-center gap-2">
            <div className={`w-2 h-2 rounded-full ${apiStatus === 'online' ? 'bg-success' : 'bg-error'}`} />
            <span className={`text-sm ${apiStatus === 'online' ? 'text-success' : 'text-error'}`}>
              API {apiStatus}
            </span>
          </div>
        </div>
      </div>
    </header>
  );
}