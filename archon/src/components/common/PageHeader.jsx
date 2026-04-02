export function PageHeader({ title, description, actions }) {
  return (
    <div className="flex flex-wrap items-start justify-between gap-4 mb-6">
      <div>
        <h2 className="font-display font-black text-2xl text-white tracking-tight">{title}</h2>
        {description && (
          <p className="mt-1 text-sm text-white/35">{description}</p>
        )}
      </div>
      {actions && <div className="flex items-center gap-2 flex-wrap">{actions}</div>}
    </div>
  )
}
