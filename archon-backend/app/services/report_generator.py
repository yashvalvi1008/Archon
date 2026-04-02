"""
Report Generator — Generates daily markdown summaries of all backup operations.
"""
import os
from datetime import datetime, timedelta
from app.db.models.backup import BackupRecord
from app.utils.logger import log_info, log_error

def generate_daily_report(db):
    """
    Queries backup records from the last 24 hours and generates a Markdown report.
    """
    try:
        now = datetime.now()
        yesterday = now - timedelta(days=1)
        
        # Query records
        records = db.query(BackupRecord).filter(BackupRecord.created_at >= yesterday).all()
        
        full_count = sum(1 for r in records if r.backup_type == "full")
        inc_count = sum(1 for r in records if r.backup_type == "incremental")
        total_backups = len(records)
        
        # Format Report
        report_lines = [
            f"# Archon Daily Backup Report",
            f"**Date Range:** {yesterday.strftime('%Y-%m-%d %H:%M:%S')} to {now.strftime('%Y-%m-%d %H:%M:%S')}",
            f"",
            f"## Quick Summary",
            f"- **Total Files Protected:** {total_backups}",
            f"- **Full Backups:** {full_count}",
            f"- **Incremental Backups:** {inc_count}",
            f"",
            f"## Detailed Job Log"
        ]
        
        if not records:
            report_lines.append("*No backups were performed in the last 24 hours.*")
        else:
            report_lines.append("| ID | Path | Type | Vault Hash | Time |")
            report_lines.append("|---|---|---|---|---|")
            for r in records[:50]:  # Limit table to 50 rows so MD doesn't break
                safe_hash = r.vault_hash[:8] + "..." if r.vault_hash else "None"
                report_lines.append(f"| {r.id} | `{os.path.basename(r.file_path)}` | **{r.backup_type.upper()}** | `{safe_hash}` | {r.created_at.strftime('%H:%M:%S')} |")
                
            if len(records) > 50:
                report_lines.append(f"*(...and {len(records) - 50} more records)*")
                
        # Write to file
        reports_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "logs", "reports")
        os.makedirs(reports_dir, exist_ok=True)
        
        report_filename = f"report_{now.strftime('%Y%m%d')}.md"
        report_path = os.path.join(reports_dir, report_filename)
        
        with open(report_path, "w", encoding="utf-8") as f:
            f.write("\n".join(report_lines))
            
        log_info(f"[REPORT] Daily summary successfully generated at: {report_path}")
        return report_path
        
    except Exception as e:
        log_error(f"[REPORT ERROR] Failed to generate daily report: {e}")
        return None
