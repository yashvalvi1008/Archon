import { Search, X } from 'lucide-react'

export function SearchBar({ value, onChange, placeholder = 'Search…', className }) {
  return (
    <div className={`relative ${className || ''}`}>
      <Search size={13} className="absolute left-3 top-1/2 -translate-y-1/2 text-white/25 pointer-events-none" />
      <input
        type="text"
        value={value}
        onChange={e => onChange(e.target.value)}
        placeholder={placeholder}
        className="input-base pl-8 pr-8"
      />
      {value && (
        <button
          onClick={() => onChange('')}
          className="absolute right-3 top-1/2 -translate-y-1/2 text-white/25 hover:text-white/50 transition-colors"
        >
          <X size={13} />
        </button>
      )}
    </div>
  )
}

export function FilterSelect({ value, onChange, options, className }) {
  return (
    <select
      value={value}
      onChange={e => onChange(e.target.value)}
      className={`input-base cursor-pointer ${className || ''}`}
    >
      {options.map(opt => (
        <option key={opt.value} value={opt.value} className="bg-[#0e0e0e] text-white">
          {opt.label}
        </option>
      ))}
    </select>
  )
}
