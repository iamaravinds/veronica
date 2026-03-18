import './FormatToolbar.css'
import { IconLink } from './Icons'

export type FormatAction = 'bold' | 'italic' | 'code' | 'bullet' | 'numbered' | 'link'

interface FormatToolbarProps {
  onFormat: (action: FormatAction) => void
  disabled?: boolean
}

export function FormatToolbar({ onFormat, disabled }: FormatToolbarProps) {
  return (
    <div className="format-toolbar">
      <button
        type="button"
        className="format-btn"
        onClick={() => onFormat('bold')}
        disabled={disabled}
        title="Bold (Ctrl+B)"
      >
        <strong>B</strong>
      </button>
      <button
        type="button"
        className="format-btn"
        onClick={() => onFormat('italic')}
        disabled={disabled}
        title="Italic (Ctrl+I)"
      >
        <em>I</em>
      </button>
      <button
        type="button"
        className="format-btn"
        onClick={() => onFormat('code')}
        disabled={disabled}
        title="Code (Ctrl+K)"
      >
        {'</>'}
      </button>
      <button
        type="button"
        className="format-btn"
        onClick={() => onFormat('bullet')}
        disabled={disabled}
        title="Bullet list (Ctrl+Shift+8)"
      >
        • •
      </button>
      <button
        type="button"
        className="format-btn"
        onClick={() => onFormat('numbered')}
        disabled={disabled}
        title="Numbered list"
      >
        1.
      </button>
      <button
        type="button"
        className="format-btn"
        onClick={() => onFormat('link')}
        disabled={disabled}
        title="Link (Ctrl+L)"
      >
        <IconLink size={16} />
      </button>
    </div>
  )
}
