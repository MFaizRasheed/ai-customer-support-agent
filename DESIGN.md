# Design System & UX Guidelines

**Product:** AI Customer Support Chat
**Stack:** React 19 · TypeScript · Vite · Tailwind CSS
**Audience:** Customer support users, administrators

---

## 1. Design Philosophy

Three principles:

1. **Clarity over decoration.** Chat messages are protagonist. Chrome is muted.
2. **Immediate feedback.** Loading states, errors, API health always visible.
3. **Calm density.** Show enough to compare without crowding.

---

## 2. Visual Identity

### Color System

Dark theme with gold accents:

| Token | Hex | Usage |
|-------|-----|-------|
| `bg-primary` | `#0c0d11` | Page background |
| `bg-secondary` | `#15171d` | Card surfaces, chat bubbles |
| `bg-tertiary` | `#1c1e26` | Input backgrounds |
| `accent-gold` | `#d4a853` | Primary actions, highlights, user bubbles |
| `accent-gold-light` | `#e8c87a` | Hover states |
| `text-primary` | `#f4f4f5` | Headings, values, user text |
| `text-secondary` | `#a1a1aa` | Body text |
| `text-muted` | `#71717a` | Labels, hints, timestamps |
| `border-color` | `#2a2d38` | Card borders, input borders |
| `success` | `#34d399` | API online, resolved tickets |
| `error` | `#f87171` | Errors, open tickets |
| `warning` | `#fbbf24` | Rate limit warning, in-progress tickets |

### Typography

| Role | Font | Size |
|------|------|------|
| Display | Playfair Display | 20-24px |
| Headings | DM Sans | 16-20px |
| Body | DM Sans | 14px |
| Labels | DM Sans | 12px |

### Layout

- Max width: 6xl (1152px)
- Responsive: single column → with sidebar
- Gap: 6 (24px), 8 (32px)
- Padding: 4 (16px), 8 (32px)

---

## 3. Components

### Header
- Logo (gold chat icon) + title "AI Support" left
- API status indicator (dot + "API online/offline") right
- Tickets button right
- Sticky, backdrop blur

### Chat Area
- Scrollable message list
- User messages: gold background, dark text, right-aligned
- Assistant messages: secondary background, light text, left-aligned
- Timestamps on messages
- Loading indicator (bouncing dots)

### Chat Input
- Textarea with auto-expand
- Character count (X / 5000)
- Send button with loading spinner
- Disabled state while loading

### Tickets Panel
- Slide-in sidebar (w-80)
- Ticket list with issue text, status select
- Status colors: OPEN (red), IN_PROGRESS (yellow), RESOLVED (green), CLOSED (gray)
- Close button

### Empty State
- Centered icon + "Start a conversation"
- Subtitle: "Ask me anything about our services"

---

## 4. Animations

| Moment | Effect |
|--------|--------|
| Page load | fadeIn (0.6s) |
| Ticket panel | slideUp (0.5s) |
| Message appear | slideUp (0.5s) |
| Button click | scale (0.98) |
| Loading dots | bounce (1s, staggered) |

---

## 5. States

| State | Treatment |
|-------|-----------|
| Empty chat | Empty state with icon |
| Loading | Spinner in input, disabled input |
| Error | Red error banner above chat |
| API offline | Red indicator in header |

---

## 6. Accessibility

- Color + text together for status (not color alone)
- Focus rings on all interactive elements
- Semantic HTML (header, main, aside)
- ARIA labels for icons and buttons

---

## 7. Responsive

| Breakpoint | Layout |
|------------|--------|
| < 640px | Single column, full-width input |
| ≥ 640px | Chat with optional tickets sidebar |
| ≥ 1024px | Full layout with sidebar |

---

## 8. API Integration

### Endpoints Used
- `GET /health` - Poll every 30s for API status
- `POST /chat` - Send messages
- `GET /chat/{session_id}` - Load history
- `GET /tickets` - List tickets
- `PATCH /tickets/{id}` - Update status

### Error Handling
- Network errors: Show error banner
- 429 Rate Limited: Show warning
- 500 Server Error: Show generic error message

### Loading States
- Initial: Empty state or history load
- Sending: Button spinner + disabled input
- Tickets: Loading spinner in panel

---

*Backend API documentation: CLAUDE.md*
*Launch guide: LAUNCH.md*