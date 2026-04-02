import { Database } from 'lucide-react'

export function EmptyState({ icon: Icon = Database, title = 'No data found', description, action }) {
  return (
    <div className="flex flex-col items-center justify-center py-16 px-4 text-center">
      <div className="p-4 rounded-2xl border border-white/10 bg-white/5 mb-4">
        <Icon size={26} className="text-white/25" />
      </div>
      <h3 className="text-sm font-semibold text-white/60 mb-1">{title}</h3>
      {description && (
        <p className="text-xs text-white/30 max-w-xs mb-4 leading-relaxed">{description}</p>
      )}
      {action}
    </div>
  )
}
