import { useState, useEffect } from 'react';
import { getTickets, updateTicketStatus, Ticket } from '../lib/api';

interface TicketsPanelProps {
  onClose: () => void;
}

const statusColors: Record<string, string> = {
  OPEN: 'bg-error',
  IN_PROGRESS: 'bg-warning',
  RESOLVED: 'bg-success',
  CLOSED: 'bg-text-muted',
};

export default function TicketsPanel({ onClose }: TicketsPanelProps) {
  const [tickets, setTickets] = useState<Ticket[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const loadTickets = async () => {
      try {
        const data = await getTickets();
        setTickets(data);
      } catch (err) {
        setError('Failed to load tickets');
      } finally {
        setLoading(false);
      }
    };

    loadTickets();
  }, []);

  const handleStatusChange = async (ticketId: number, newStatus: string) => {
    try {
      await updateTicketStatus(ticketId, newStatus);
      setTickets(prev => prev.map(t =>
        t.id === ticketId ? { ...t, status: newStatus as Ticket['status'] } : t
      ));
    } catch (err) {
      setError('Failed to update ticket');
    }
  };

  return (
    <aside className="w-80 flex-shrink-0 bg-bg-secondary border border-border-color rounded-xl overflow-hidden animate-slideUp">
      <div className="p-4 border-b border-border-color flex items-center justify-between">
        <h2 className="font-display text-lg text-text-primary">Support Tickets</h2>
        <button
          onClick={onClose}
          className="text-text-muted hover:text-text-primary transition-colors"
        >
          <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
          </svg>
        </button>
      </div>

      <div className="p-4 max-h-[calc(100vh-200px)] overflow-y-auto">
        {loading ? (
          <div className="flex justify-center py-8">
            <div className="w-6 h-6 border-2 border-accent-gold border-t-transparent rounded-full animate-spin" />
          </div>
        ) : error ? (
          <p className="text-error text-sm text-center py-4">{error}</p>
        ) : tickets.length === 0 ? (
          <div className="text-center py-8">
            <p className="text-text-muted text-sm">No tickets yet</p>
          </div>
        ) : (
          <div className="space-y-3">
            {tickets.map((ticket) => (
              <div
                key={ticket.id}
                className="bg-bg-tertiary rounded-lg p-3 border border-border-color hover:border-accent-gold/30 transition-colors"
              >
                <div className="flex items-start justify-between gap-2">
                  <div className="flex-1 min-w-0">
                    <p className="text-text-primary text-sm font-medium truncate">
                      {ticket.issue}
                    </p>
                    <p className="text-text-muted text-xs mt-1">
                      {new Date(ticket.created_at).toLocaleString()}
                    </p>
                  </div>
                  <select
                    value={ticket.status}
                    onChange={(e) => handleStatusChange(ticket.id, e.target.value)}
                    className={`text-xs px-2 py-1 rounded ${statusColors[ticket.status]} text-bg-primary font-medium cursor-pointer`}
                  >
                    <option value="OPEN">Open</option>
                    <option value="IN_PROGRESS">In Progress</option>
                    <option value="RESOLVED">Resolved</option>
                    <option value="CLOSED">Closed</option>
                  </select>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </aside>
  );
}