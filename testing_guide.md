# Archon — Complete Feature Testing Guide

> **Both servers must be running before you begin.**
> - Frontend: `npm run dev` → http://localhost:5173
> - Backend: `python -m uvicorn app.main:app --port 8000` (in `archon-backend/`)

---

## 1. Authentication

### 1.1 Login as Admin
1. Open http://localhost:5173
2. You should be **redirected** to `/auth/login` automatically
3. Enter email `admin@archon.io` and password `demo`
4. Click **Sign In**
5. ✅ **Expected:** Redirects to `/admin` — Admin Dashboard loads with stat cards

### 1.2 Login as User
1. Logout first (bottom of sidebar → logout arrow)
2. Enter `user@archon.io` / `demo` → Sign In
3. ✅ **Expected:** Redirects to `/user` — User Dashboard loads

### 1.3 Wrong Credentials
1. On login page, enter any invalid email/password → Sign In
2. ✅ **Expected:** Red error banner — "Invalid email or password"

### 1.4 Register a New Account
1. Click **"Request access →"** on the login page
2. Fill in Full Name, Email, Password (min 6 chars), Confirm Password
3. Check the Terms checkbox → **Create Account**
4. ✅ **Expected:** Redirects to `/user` dashboard (or `/admin` if role = admin selected)
5. **Validation test:** Try submitting with empty fields or mismatched passwords → inline errors appear

### 1.5 Password Strength Bar
1. On the Register page, start typing in the Password field
2. ✅ **Expected:** Strength bar appears below — changes from red → orange → yellow → green as you add uppercase, numbers, symbols

### 1.6 Protected Routes
1. While logged out, manually navigate to http://localhost:5173/admin
2. ✅ **Expected:** Redirected back to `/auth/login`

### 1.7 Role Enforcement
1. Login as a **user** (not admin)
2. Manually navigate to http://localhost:5173/admin
3. ✅ **Expected:** Redirected to `/user` — users cannot access admin routes

---

## 2. Layout & Navigation

### 2.1 Sidebar Navigation (Admin)
While logged in as admin, click each sidebar item and verify the page loads:
| Sidebar Link | Expected URL | Expected Page Title |
|---|---|---|
| Dashboard | `/admin` | Admin Dashboard |
| User Management | `/admin/users` | User Management |
| Backup Monitoring | `/admin/backups` | Backup Monitoring |
| System Logs | `/admin/logs` | System Logs |
| System Settings | `/admin/settings` | System Settings |

### 2.2 Sidebar Navigation (User)
| Sidebar Link | Expected URL | Expected Page Title |
|---|---|---|
| Dashboard | `/user` | User Dashboard |
| Database Connection | `/user/connection` | Database Connection |
| Backup Management | `/user/backups` | Backup Management |
| Restore | `/user/restore` | Restore Database |
| Backup History | `/user/history` | Backup History |

### 2.3 Sidebar Collapse / Expand
1. Click **"Collapse"** at the bottom of the sidebar
2. ✅ **Expected:** Sidebar shrinks to icon-only (68px wide), labels disappear, main content fills the space with no overlap
3. Hover over any icon → ✅ **Expected:** Tooltip with page name appears
4. Click the **expand icon** → sidebar restores to full width

### 2.4 Breadcrumbs
1. Navigate to any deep page (e.g., User Management)
2. ✅ **Expected:** Topbar shows `Admin Dashboard > User Management` breadcrumb trail

### 2.5 Page Title in Topbar
1. Navigate to different pages
2. ✅ **Expected:** The topbar title updates to match the current page name

### 2.6 Keyboard Search Shortcut
1. On any dashboard page, press `Ctrl+K` (or `Cmd+K` on Mac)
2. ✅ **Expected:** The search bar in the topbar gains focus and expands

---

## 3. Notification Bell (Topbar)

### 3.1 Open Notification Panel
1. Click the **🔔 bell icon** in the top-right of the topbar
2. ✅ **Expected:** A panel drops down showing 4 notifications (Backup Failed, Storage at 78%, Full Backup Complete, Scheduler Running) with colored icons

### 3.2 Badge Count
1. The bell icon should show a white badge with **"4"** when all notifications are unread
2. ✅ **Expected:** Badge is visible by default on login

### 3.3 Dismiss a Notification
1. Open the notification panel
2. Hover over any notification row
3. ✅ **Expected:** An **✕** dismiss button appears on the right
4. Click it → ✅ **Expected:** That notification disappears, badge count drops by 1

### 3.4 Clear All Notifications
1. Open the panel → click **"Clear all"** in the header
2. ✅ **Expected:** All notifications removed, panel shows "No new notifications", badge disappears from bell icon

### 3.5 Click Outside to Close
1. Open the notification panel
2. Click anywhere outside the panel (on the page content)
3. ✅ **Expected:** Panel closes

---

## 4. Admin — Dashboard

1. Login as admin → navigate to `/admin`
2. ✅ **Expected results:**
   - **Total Users** stat card shows the number of registered users
   - **Databases** shows count
   - **Total Backups** shows count
   - **Success Rate** shows percentage
   - **Backup Activity** area chart renders with Full + Incremental lines over 14 days
   - **System Health** panel shows MySQL Server, Cron Scheduler, Backup Engine, Storage Monitor — each with a colored status badge (online/running)
   - **Storage Usage** progress bar with "X used of 2 TB"
   - **Storage by Database** donut/pie chart renders
   - **Recent Backup Events** shows Last Full Backup and Last Incremental times with timestamps

---

## 5. Admin — User Management

1. Navigate to **User Management** (`/admin/users`)
2. ✅ **Expected:** Table loads with user rows (username, email, database, last backup, status, actions)

### 5.1 Search Users
1. Type a name or email in the **search bar**
2. ✅ **Expected:** Table filters in real-time to matching users

### 5.2 Filter by Status
1. Use the **Status** dropdown → select "Active" or "Disabled"
2. ✅ **Expected:** Only users with that status show

### 5.3 Disable / Enable a User
1. Click **Disable** next to an active user
2. ✅ **Expected:** Toast notification "Disabling user…" → "User disabled successfully"; status badge changes to Disabled
3. Click **Enable** on the disabled user → ✅ **Expected:** Status reverts to Active

### 5.4 Delete a User
1. Click **Delete** (trash icon) next to any user
2. ✅ **Expected:** A confirmation modal appears with the user's name
3. Click **Cancel** → modal closes, no change
4. Click **Delete** again → **Delete User** in the modal → ✅ **Expected:** User removed from table, toast "User deleted"

### 5.5 Refresh
1. Click the **Refresh** button in the page header
2. ✅ **Expected:** Table reloads (loading skeleton briefly, then data)

---

## 6. Admin — Backup Monitoring

1. Navigate to **Backup Monitoring** (`/admin/backups`)
2. ✅ **Expected:** Stats row + table with all backup records

### 6.1 Stats Cards
- Total Records, Successful, Failed, Full Backups — all show counts

### 6.2 Search Backups
1. Type in the search box (try a partial backup ID or path)
2. ✅ **Expected:** Table filters to matching rows

### 6.3 Filter by Type / Status
1. Use **Type** dropdown → "Full" or "Incremental"
2. Use **Status** dropdown → "Success" or "Failed"
3. ✅ **Expected:** Table filters accordingly

### 6.4 Copy Hash
1. Click any hash cell in the SHA-256 column
2. ✅ **Expected:** Text changes to "✓ Copied" for 1.5s, hash copied to clipboard

### 6.5 View Backup Detail (Eye Icon)
1. Click the **👁 eye icon** on any backup row
2. ✅ **Expected:** A modal opens showing full backup details: ID, User, Database, Type, Status, Timestamp, File Size, SHA-256 hash
3. Click **✕** or outside the modal to close

### 6.6 Refresh
1. Click **Refresh** → ✅ table reloads

---

## 7. Admin — System Logs

1. Navigate to **System Logs** (`/admin/logs`)
2. ✅ **Expected:** Terminal-style log viewer loads with entries showing timestamp, level badge, context label, and message

### 7.1 Log Entries
- Each row shows: `timestamp | [INFO/ERROR/WARNING] | context | message`
- Error rows have a red tint background; warnings have amber

### 7.2 Filter by Level
1. Use the **Level** dropdown → select "Errors", "Warnings", or "Info"
2. ✅ **Expected:** Only logs of that level show

### 7.3 Summary Pills
- Top of page shows count pills: **X Errors**, **X Warnings**, **X Info**

### 7.4 Auto-scroll
1. Uncheck **Auto-scroll** checkbox → manually scroll up
2. ✅ **Expected:** Viewport stays where you scrolled; re-enable → scrolls to bottom

### 7.5 Export Logs
1. Click **Export** in the page header
2. ✅ **Expected:** A `.txt` file downloads named `archon-logs-[timestamp].txt`
3. Open the file — format should be `[date] [LEVEL] [context] message`

### 7.6 Refresh Logs
1. Click **Refresh** → logs reload from the backend

---

## 8. Admin — System Settings

1. Navigate to **System Settings** (`/admin/settings`)
2. ✅ **Expected:** Settings form loads with all fields populated

### 8.1 Backup Directory
1. Change the text in the **Backup Directory** field
2. ✅ **Expected:** Input updates

### 8.2 Storage Limit Slider
1. Drag the **Storage Limit** slider
2. ✅ **Expected:** Value label updates live (e.g., `1.0 TB`, `2.5 TB`)

### 8.3 Retention Days
1. Change the **Retention Period** number input
2. ✅ **Expected:** Value updates

### 8.4 Cron Schedule Presets
1. Use the **Full Backup Schedule** dropdown → pick "Daily at 2:00 AM"
2. ✅ **Expected:** The cron expression input below auto-fills with `0 2 * * *`
3. You can also manually type a custom cron expression

### 8.5 Toggle Switches
1. Click each toggle (Automated Backups, Compression, Email Notifications)
2. ✅ **Expected:** Toggle animates on/off with smooth slide

### 8.6 Save Settings
1. Make any change → click **Save Changes** (either button)
2. ✅ **Expected:** Button shows spinner → "Saving…" → toast "Settings saved successfully"

---

## 9. User — Dashboard

1. Login as user → navigate to `/user`
2. ✅ **Expected:**
   - Green banner: "Database archon_backup.db — connected"
   - Stat cards: Total Backups, Storage Used, Last Full, Last Incremental
   - Storage usage progress bar
   - My Backup Activity chart
   - Quick Actions cards: Create Backup, Restore Database, View History (all are clickable links)

### 9.1 Quick Action Links
1. Click **"Create Backup"** → ✅ navigates to `/user/backups`
2. Click **"Restore Database"** → ✅ navigates to `/user/restore`
3. Click **"View History"** → ✅ navigates to `/user/history`

---

## 10. User — Database Connection

1. Navigate to **Database Connection** (`/user/connection`)
2. ✅ **Expected:** Form with Host, Port, Database Name, Username, Password fields

### 10.1 Validation
1. Clear all fields → click **Test Connection**
2. ✅ **Expected:** Red inline error messages appear under each required field

### 10.2 Test Connection
1. Fill in all fields (any values) → click **Test Connection**
2. ✅ **Expected:** Button shows spinner → green success banner: "Connection successful! MySQL 8.0 is reachable." with MySQL version

### 10.3 Toggle Password Visibility
1. Click the **👁 eye icon** next to the password field
2. ✅ **Expected:** Password reveals/hides

### 10.4 Save Connection
1. Fill fields → click **Save Connection**
2. ✅ **Expected:** Spinner → toast "Database connection saved"

---

## 11. User — Backup Management

1. Navigate to **Backup Management** (`/user/backups`)
2. ✅ **Expected:** Two backup type cards (Full Backup, Incremental Backup) + history table below

### 11.1 Trigger Full Backup
1. Click **Start Full Backup**
2. ✅ **Expected:**
   - Button changes to "Running…" with spinner
   - A progress banner appears below the cards: "Full backup in progress…"
   - After completion: toast "Full backup completed!"
   - New backup row appears at the top of the history table

### 11.2 Trigger Incremental Backup
1. Click **Start Incremental Backup**
2. ✅ **Expected:** Same flow as above with "Incremental backup completed!"

### 11.3 Backup History Table
- Columns: Backup ID, Type badge, Timestamp, Size, SHA-256 (truncated), Status badge
- ✅ **Expected:** Rows are sortable by clicking column headers

---

## 12. User — Restore

1. Navigate to **Restore** (`/user/restore`)
2. ✅ **Expected:** Warning banner + list of available restore points

### 12.1 Select a Backup
1. Click any backup item in the list
2. ✅ **Expected:** Item highlights with a white border; shows "Selected ✓" label; a sticky bottom bar appears

### 12.2 Sticky Bottom Bar
- Shows the selected backup ID and timestamp
- Contains a red **"Restore This Backup"** button

### 12.3 Restore Confirmation Modal
1. Click **Restore This Backup**
2. ✅ **Expected:** Modal opens showing the backup ID and a warning that data after that point will be lost
3. Click **Cancel** → modal closes, nothing happens

### 12.4 Perform Restore
1. Open the confirm modal → click **Yes, Restore**
2. ✅ **Expected:**
   - Modal shows spinning animation "Restoring database…"
   - After completion: modal closes, page transitions to a success screen with a green checkmark, backup ID, and restore timestamp
3. Click **"Restore Another Backup"** → back to the restore list

---

## 13. User — Backup History

1. Navigate to **Backup History** (`/user/history`)
2. ✅ **Expected:** 4 stat cards + filter bar + full backup table

### 13.1 Stat Cards
- Total Backups, Successful, Failed, Full Backups — show live counts from the table

### 13.2 Search
1. Type in the search bar (try a backup ID or type name)
2. ✅ **Expected:** Table filters, count updates below ("Showing X of Y records")

### 13.3 Filter by Type
1. Use the **Type** dropdown → "Full" or "Incremental"
2. ✅ **Expected:** Table filters accordingly

### 13.4 Export CSV
1. Click **Export CSV** button (top right)
2. ✅ **Expected:** A `.csv` file downloads with columns: ID, Type, Timestamp, Size, SHA-256, Status

---

## 14. Logout

1. In the sidebar (expanded), click the **→ logout arrow** next to your username
2. ✅ **Expected:** Session cleared, redirected to `/auth/login`
3. Try navigating back to `/admin` or `/user` — ✅ **Expected:** Redirected to login again

---

## Quick Demo Credentials

| Role | Email | Password |
|---|---|---|
| Admin | `admin@archon.io` | `demo` |
| User | `user@archon.io` | `demo` |
