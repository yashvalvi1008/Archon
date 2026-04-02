import { useState } from 'react'
import { UserX, Trash2, UserCheck, RefreshCw } from 'lucide-react'
import { formatDistanceToNow } from 'date-fns'
import toast from 'react-hot-toast'
import { adminApi } from '../../services/api.js'
import { useAsync } from '../../hooks/useAsync.js'
import { DataTable } from '../../components/common/DataTable.jsx'
import { SearchBar, FilterSelect } from '../../components/common/SearchBar.jsx'
import { PageHeader } from '../../components/common/PageHeader.jsx'
import { StatusBadge } from '../../components/ui/Badge.jsx'
import { Modal } from '../../components/ui/Modal.jsx'

export default function UserManagement() {
  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState('all')
  const [deleteTarget, setDeleteTarget] = useState(null)

  const { data: users, loading, execute: reload, setData } = useAsync(
    () => adminApi.getUsers({ search, status: statusFilter }),
    [search, statusFilter]
  )

  const handleDisable = async (user) => {
    const isActive = user.status === 'active'
    const action = isActive ? adminApi.disableUser(user.id) : adminApi.enableUser(user.id)
    toast.promise(action, {
      loading: `${isActive ? 'Disabling' : 'Enabling'} user…`,
      success: () => {
        setData(users.map(u => u.id === user.id ? { ...u, status: isActive ? 'disabled' : 'active' } : u))
        return `User ${isActive ? 'disabled' : 'enabled'} successfully`
      },
      error: 'Action failed',
    })
  }

  const handleDelete = async () => {
    if (!deleteTarget) return
    toast.promise(adminApi.deleteUser(deleteTarget.id), {
      loading: 'Deleting user…',
      success: () => {
        setData(users.filter(u => u.id !== deleteTarget.id))
        setDeleteTarget(null)
        return 'User deleted'
      },
      error: 'Delete failed',
    })
  }

  const columns = [
    { key: 'username', label: 'Username', sortable: true,
      render: (v, row) => (
        <div className="flex items-center gap-2.5">
          <div className="w-7 h-7 rounded-full bg-white/10 border border-white/15 flex items-center justify-center text-white text-xs font-semibold shrink-0">
            {(v?.[0] || '?').toUpperCase()}
          </div>
          <div>
            <p className="font-medium text-white/80 text-sm">{v}</p>
            <p className="text-xs text-white/30">{row.email}</p>
          </div>
        </div>
      )
    },
    { key: 'database', label: 'Database', sortable: true,
      render: v => <span className="font-mono text-xs bg-white/5 border border-white/10 px-2 py-0.5 rounded text-white/60">{v || '—'}</span>
    },
    { key: 'lastBackup', label: 'Last Backup', sortable: true,
      render: v => (
        <span className="text-xs text-white/40">
          {v ? formatDistanceToNow(new Date(v), { addSuffix: true }) : '—'}
        </span>
      )
    },
    { key: 'status', label: 'Status',
      render: v => <StatusBadge status={v} />
    },
    { key: 'id', label: 'Actions', className: 'text-right',
      render: (_, row) => (
        <div className="flex items-center justify-end gap-1">
          <button
            onClick={() => handleDisable(row)}
            className="btn-ghost text-xs"
            title={row.status === 'active' ? 'Disable user' : 'Enable user'}
          >
            {row.status === 'active'
              ? <><UserX size={14} /><span className="hidden sm:inline">Disable</span></>
              : <><UserCheck size={14} /><span className="hidden sm:inline">Enable</span></>
            }
          </button>
          <button
            onClick={() => setDeleteTarget(row)}
            className="btn-ghost text-xs text-red-400 hover:bg-red-500/10"
            title="Delete user"
          >
            <Trash2 size={14} />
            <span className="hidden sm:inline">Delete</span>
          </button>
        </div>
      )
    },
  ]

  return (
    <div className="space-y-5 animate-slide-up">
      <PageHeader
        title="User Management"
        description="Manage registered users and their database connections"
        actions={
          <button onClick={reload} className="btn-secondary">
            <RefreshCw size={14} /> Refresh
          </button>
        }
      />

      {/* Filters */}
      <div className="card p-4">
        <div className="flex flex-wrap gap-3">
          <SearchBar
            value={search}
            onChange={setSearch}
            placeholder="Search by name, email, or database…"
            className="flex-1 min-w-48"
          />
          <FilterSelect
            value={statusFilter}
            onChange={setStatusFilter}
            className="w-36"
            options={[
              { value: 'all', label: 'All Statuses' },
              { value: 'active', label: 'Active' },
              { value: 'disabled', label: 'Disabled' },
            ]}
          />
        </div>

        {/* Count */}
        {!loading && users && (
          <p className="text-xs text-white/40 mt-3">
            Showing <span className="font-medium text-white/60">{users.length}</span> users
          </p>
        )}
      </div>

      {/* Table */}
      <div className="card overflow-hidden">
        <DataTable columns={columns} data={users} loading={loading} />
      </div>

      {/* Delete confirm modal */}
      <Modal
        open={!!deleteTarget}
        onClose={() => setDeleteTarget(null)}
        title="Delete User"
        size="sm"
        footer={
          <>
            <button className="btn-secondary" onClick={() => setDeleteTarget(null)}>Cancel</button>
            <button className="btn-danger" onClick={handleDelete}>Delete User</button>
          </>
        }
      >
        <div className="text-center space-y-3">
          <div className="w-12 h-12 rounded-full bg-red-500/10 border border-red-500/20 flex items-center justify-center mx-auto">
            <Trash2 size={22} className="text-red-400" />
          </div>
          <div>
            <p className="text-sm font-medium text-white/80">
              Delete <span className="font-semibold text-white">{deleteTarget?.username}</span>?
            </p>
            <p className="text-xs text-white/40 mt-1">
              This will permanently remove the user and all associated backup metadata.
              This action cannot be undone.
            </p>
          </div>
        </div>
      </Modal>
    </div>
  )
}
