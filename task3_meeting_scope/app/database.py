
import json
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "projects.db"


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS projects (
                project_id TEXT PRIMARY KEY,
                client_name TEXT NOT NULL,
                project_name TEXT NOT NULL,
                analysis_json TEXT NOT NULL,
                sow_json TEXT NOT NULL,
                approved INTEGER NOT NULL DEFAULT 0,
                approval_comments TEXT,
                followups_json TEXT NOT NULL DEFAULT '[]'
            )
        """)


def save_project(project_id, client_name, project_name, analysis, sow):
    with get_connection() as connection:
        connection.execute("""
            INSERT INTO projects (
                project_id, client_name, project_name,
                analysis_json, sow_json
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            project_id,
            client_name,
            project_name,
            json.dumps(analysis),
            json.dumps(sow)
        ))


def get_project(project_id):
    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM projects WHERE project_id = ?",
            (project_id,)
        ).fetchone()

    if row is None:
        return None

    return {
        "project_id": row["project_id"],
        "client_name": row["client_name"],
        "project_name": row["project_name"],
        "analysis": json.loads(row["analysis_json"]),
        "sow": json.loads(row["sow_json"]),
        "approved": bool(row["approved"]),
        "approval_comments": row["approval_comments"],
        "followups": json.loads(row["followups_json"])
    }


def save_followup(project_id, transcript, comparison):
    with get_connection() as connection:
        row = connection.execute(
            "SELECT followups_json FROM projects WHERE project_id = ?",
            (project_id,)
        ).fetchone()

        if row is None:
            return False

        followups = json.loads(row["followups_json"])
        followups.append({
            "transcript": transcript,
            "comparison": comparison
        })

        connection.execute(
            "UPDATE projects SET followups_json = ? WHERE project_id = ?",
            (json.dumps(followups), project_id)
        )

    return True


def update_approval(project_id, approved, comments):
    project = get_project(project_id)

    if project is None:
        return False

    project["sow"]["status"] = "approved" if approved else "rejected"

    with get_connection() as connection:
        connection.execute("""
            UPDATE projects
            SET approved = ?, approval_comments = ?, sow_json = ?
            WHERE project_id = ?
        """, (
            int(approved),
            comments,
            json.dumps(project["sow"]),
            project_id
        ))

    return True
