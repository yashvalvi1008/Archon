// Mock data factory for ARCHON platform
import { subDays, subHours, subMinutes, format } from 'date-fns'

const now = new Date()

// ─── Users ───────────────────────────────────────────────────────────────────
export const mockUsers = [
  { id: 'u1', username: 'john.doe', email: 'john@acme.com', database: 'acme_prod', lastBackup: subHours(now, 2), status: 'active', role: 'user' },
  { id: 'u2', username: 'sarah.k', email: 'sarah@techcorp.io', database: 'techcorp_db', lastBackup: subHours(now, 5), status: 'active', role: 'user' },
  { id: 'u3', username: 'mike.wilson', email: 'mike@startup.dev', database: 'startup_dev', lastBackup: subDays(now, 1), status: 'active', role: 'user' },
  { id: 'u4', username: 'alice.chen', email: 'alice@enterprise.net', database: 'enterprise_db', lastBackup: subDays(now, 3), status: 'disabled', role: 'user' },
  { id: 'u5', username: 'bob.martin', email: 'bob@cloudco.io', database: 'cloudco_main', lastBackup: subHours(now, 1), status: 'active', role: 'user' },
  { id: 'u6', username: 'diana.ross', email: 'diana@nexus.co', database: 'nexus_prod', lastBackup: subDays(now, 7), status: 'active', role: 'user' },
  { id: 'u7', username: 'ethan.lee', email: 'ethan@datastream.io', database: 'ds_analytics', lastBackup: subDays(now, 2), status: 'active', role: 'user' },
]

// ─── Backups ──────────────────────────────────────────────────────────────────
const genHash = (seed) => {
  const chars = '0123456789abcdef'
  let hash = ''
  for (let i = 0; i < 64; i++) hash += chars[(seed * (i + 13) * 7919) % 16]
  return hash
}

export const mockBackups = [
  { id: 'bk-001', userId: 'u1', user: 'john.doe', database: 'acme_prod', type: 'full', timestamp: subHours(now, 2), size: '2.4 GB', hash: genHash(1), status: 'success' },
  { id: 'bk-002', userId: 'u2', user: 'sarah.k', database: 'techcorp_db', type: 'incremental', timestamp: subHours(now, 3), size: '145 MB', hash: genHash(2), status: 'success' },
  { id: 'bk-003', userId: 'u3', user: 'mike.wilson', database: 'startup_dev', type: 'full', timestamp: subHours(now, 5), size: '890 MB', hash: genHash(3), status: 'success' },
  { id: 'bk-004', userId: 'u5', user: 'bob.martin', database: 'cloudco_main', type: 'incremental', timestamp: subHours(now, 6), size: '67 MB', hash: genHash(4), status: 'failed' },
  { id: 'bk-005', userId: 'u1', user: 'john.doe', database: 'acme_prod', type: 'incremental', timestamp: subHours(now, 8), size: '312 MB', hash: genHash(5), status: 'success' },
  { id: 'bk-006', userId: 'u6', user: 'diana.ross', database: 'nexus_prod', type: 'full', timestamp: subDays(now, 1), size: '5.1 GB', hash: genHash(6), status: 'success' },
  { id: 'bk-007', userId: 'u7', user: 'ethan.lee', database: 'ds_analytics', type: 'incremental', timestamp: subDays(now, 1), size: '223 MB', hash: genHash(7), status: 'success' },
  { id: 'bk-008', userId: 'u4', user: 'alice.chen', database: 'enterprise_db', type: 'full', timestamp: subDays(now, 2), size: '8.9 GB', hash: genHash(8), status: 'success' },
  { id: 'bk-009', userId: 'u2', user: 'sarah.k', database: 'techcorp_db', type: 'full', timestamp: subDays(now, 2), size: '1.8 GB', hash: genHash(9), status: 'success' },
  { id: 'bk-010', userId: 'u3', user: 'mike.wilson', database: 'startup_dev', type: 'incremental', timestamp: subDays(now, 3), size: '98 MB', hash: genHash(10), status: 'failed' },
  { id: 'bk-011', userId: 'u5', user: 'bob.martin', database: 'cloudco_main', type: 'full', timestamp: subDays(now, 3), size: '3.2 GB', hash: genHash(11), status: 'success' },
  { id: 'bk-012', userId: 'u1', user: 'john.doe', database: 'acme_prod', type: 'full', timestamp: subDays(now, 7), size: '2.1 GB', hash: genHash(12), status: 'success' },
]

// ─── Logs ─────────────────────────────────────────────────────────────────────
export const mockLogs = [
  { id: 1, level: 'info', message: 'Full backup completed: acme_prod (bk-001)', timestamp: subHours(now, 2), source: 'backup-engine' },
  { id: 2, level: 'info', message: 'Incremental backup completed: techcorp_db (bk-002)', timestamp: subHours(now, 3), source: 'backup-engine' },
  { id: 3, level: 'info', message: 'Full backup completed: startup_dev (bk-003)', timestamp: subHours(now, 5), source: 'backup-engine' },
  { id: 4, level: 'error', message: 'Incremental backup FAILED: cloudco_main — Connection timeout after 30s', timestamp: subHours(now, 6), source: 'backup-engine' },
  { id: 5, level: 'warning', message: 'Storage usage at 78% — consider increasing limit', timestamp: subHours(now, 7), source: 'storage-monitor' },
  { id: 6, level: 'info', message: 'Cron job executed: scheduled_backup_all_users', timestamp: subHours(now, 8), source: 'cron-scheduler' },
  { id: 7, level: 'info', message: 'User login: john.doe from 192.168.1.42', timestamp: subHours(now, 9), source: 'auth-service' },
  { id: 8, level: 'info', message: 'User registered: ethan.lee (ds_analytics)', timestamp: subHours(now, 12), source: 'auth-service' },
  { id: 9, level: 'error', message: 'Hash mismatch detected during verification: bk-010 — file may be corrupted', timestamp: subDays(now, 1), source: 'integrity-check' },
  { id: 10, level: 'info', message: 'Restore completed: nexus_prod from bk-006', timestamp: subDays(now, 1), source: 'restore-engine' },
  { id: 11, level: 'warning', message: 'Cron job delayed: next execution in 15 minutes due to high CPU', timestamp: subDays(now, 1), source: 'cron-scheduler' },
  { id: 12, level: 'info', message: 'System settings updated: backup directory changed', timestamp: subDays(now, 2), source: 'admin' },
  { id: 13, level: 'info', message: 'Full backup completed: enterprise_db (bk-008)', timestamp: subDays(now, 2), source: 'backup-engine' },
  { id: 14, level: 'error', message: 'Database connection refused: startup_dev — auth error', timestamp: subDays(now, 3), source: 'db-connector' },
  { id: 15, level: 'info', message: 'ARCHON system started successfully — all services nominal', timestamp: subDays(now, 4), source: 'system' },
]

// ─── Chart data ───────────────────────────────────────────────────────────────
export const backupTrendData = Array.from({ length: 14 }, (_, i) => ({
  date: format(subDays(now, 13 - i), 'MMM d'),
  full: Math.floor(Math.random() * 4) + 1,
  incremental: Math.floor(Math.random() * 8) + 2,
}))

export const storageData = [
  { name: 'acme_prod', value: 24, fill: '#3b82f6' },
  { name: 'techcorp_db', value: 18, fill: '#8b5cf6' },
  { name: 'enterprise_db', value: 15, fill: '#06b6d4' },
  { name: 'nexus_prod', value: 12, fill: '#10b981' },
  { name: 'cloudco_main', value: 10, fill: '#f59e0b' },
  { name: 'Others', value: 21, fill: '#94a3b8' },
]

// ─── System stats ─────────────────────────────────────────────────────────────
export const systemStats = {
  totalUsers: 7,
  totalDatabases: 7,
  totalBackups: 284,
  storageUsed: '1.2 TB',
  storageLimit: '2 TB',
  storagePercent: 62,
  lastFullBackup: subHours(now, 2),
  lastIncrementalBackup: subMinutes(now, 47),
  mysqlStatus: 'online',
  cronStatus: 'running',
  successRate: 94.2,
}
