"""
Script unique de migration des données depuis database.db (SQLite) vers PostgreSQL.
Préserve les IDs existants et réinitialise les séquences SERIAL PostgreSQL.
"""

import os
import sqlite3
from db import get_db_connection

SQLITE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "database.db")


def create_postgres_schema(pg_conn):
    pg_conn.execute('''
        CREATE TABLE IF NOT EXISTS courses (
            id SERIAL PRIMARY KEY,
            title TEXT NOT NULL,
            "desc" TEXT,
            domain TEXT,
            duration DOUBLE PRECISION,
            level TEXT,
            pdf_url TEXT,
            script TEXT,
            slides_data TEXT,
            visibility TEXT DEFAULT 'public',
            target_directions TEXT DEFAULT '',
            target_postes TEXT DEFAULT '',
            thumbnail_url TEXT DEFAULT '',
            audio_url TEXT DEFAULT '',
            timestamps_url TEXT DEFAULT '',
            pptx_url TEXT DEFAULT '',
            base_filename TEXT DEFAULT '',
            quiz_data TEXT DEFAULT '',
            tutor_voice TEXT DEFAULT ''
        )
    ''')

    pg_conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            matricule TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            nom TEXT NOT NULL,
            prenom TEXT NOT NULL,
            email TEXT,
            poste TEXT,
            direction TEXT,
            role TEXT NOT NULL,
            created_by INTEGER DEFAULT 1,
            statut_contrat TEXT DEFAULT 'CDI',
            date_embauche TEXT DEFAULT '',
            manager TEXT DEFAULT ''
        )
    ''')

    pg_conn.execute('''
        CREATE TABLE IF NOT EXISTS course_assignments (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL,
            course_id INTEGER NOT NULL,
            assigned_by INTEGER,
            assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status TEXT DEFAULT 'assigned',
            source_rule_id INTEGER DEFAULT NULL,
            due_date TEXT DEFAULT NULL,
            is_overdue INTEGER DEFAULT 0,
            qcm_score DOUBLE PRECISION DEFAULT NULL,
            oral_score DOUBLE PRECISION DEFAULT NULL,
            final_score DOUBLE PRECISION DEFAULT NULL,
            passed INTEGER DEFAULT 0,
            completed_at TIMESTAMP DEFAULT NULL,
            UNIQUE(user_id, course_id)
        )
    ''')

    pg_conn.execute('''
        CREATE TABLE IF NOT EXISTS user_consents (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL,
            disclosure_version TEXT NOT NULL,
            accepted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status TEXT DEFAULT 'accepted',
            ip_address TEXT DEFAULT ''
        )
    ''')

    pg_conn.execute('''
        CREATE TABLE IF NOT EXISTS oral_evaluations (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL,
            course_id INTEGER NOT NULL,
            audio_filename TEXT DEFAULT '',
            transcript TEXT DEFAULT '',
            score_oral DOUBLE PRECISION DEFAULT 0.0,
            feedback TEXT DEFAULT '',
            evaluator_id INTEGER DEFAULT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    pg_conn.execute('''
        CREATE TABLE IF NOT EXISTS document_downloads (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL,
            course_id INTEGER NOT NULL,
            module_id INTEGER DEFAULT 1,
            doc_type TEXT NOT NULL,
            filename TEXT NOT NULL,
            downloaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    pg_conn.execute('''
        CREATE TABLE IF NOT EXISTS audit_logs (
            id SERIAL PRIMARY KEY,
            user_id INTEGER,
            action TEXT NOT NULL,
            object_type TEXT DEFAULT '',
            object_id TEXT DEFAULT '',
            metadata_json TEXT DEFAULT '',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    pg_conn.execute('''
        CREATE TABLE IF NOT EXISTS active_user_pings (
            id SERIAL PRIMARY KEY,
            user_id INTEGER UNIQUE NOT NULL,
            last_ping TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            course_id INTEGER DEFAULT NULL,
            module_id INTEGER DEFAULT NULL
        )
    ''')

    pg_conn.execute('''
        CREATE TABLE IF NOT EXISTS assignment_rules (
            id SERIAL PRIMARY KEY,
            name TEXT NOT NULL,
            description TEXT DEFAULT '',
            target_direction TEXT DEFAULT '',
            target_poste TEXT DEFAULT '',
            target_contrat TEXT DEFAULT '',
            max_anciennete_days INTEGER DEFAULT NULL,
            course_ids TEXT NOT NULL,
            is_active INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            created_by INTEGER DEFAULT 1
        )
    ''')

    pg_conn.execute('''
        CREATE TABLE IF NOT EXISTS course_evaluations (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL,
            course_id INTEGER NOT NULL,
            score DOUBLE PRECISION NOT NULL,
            total_questions INTEGER NOT NULL,
            correct_answers INTEGER NOT NULL,
            answers_json TEXT,
            diagnostic_json TEXT,
            passed INTEGER DEFAULT 0,
            completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    pg_conn.execute('''
        CREATE TABLE IF NOT EXISTS user_course_progress (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL,
            course_id INTEGER NOT NULL,
            completed_training INTEGER DEFAULT 0,
            completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            current_slide INTEGER DEFAULT 1,
            total_slides INTEGER DEFAULT 1,
            progress_percent DOUBLE PRECISION DEFAULT 0.0,
            last_mode TEXT DEFAULT 'presentation',
            updated_at TIMESTAMP DEFAULT NULL,
            UNIQUE(user_id, course_id)
        )
    ''')

    pg_conn.execute('''
        CREATE TABLE IF NOT EXISTS course_modules (
            id SERIAL PRIMARY KEY,
            course_id INTEGER NOT NULL,
            module_order INTEGER NOT NULL DEFAULT 1,
            title TEXT NOT NULL,
            "desc" TEXT DEFAULT '',
            start_slide INTEGER DEFAULT 1,
            end_slide INTEGER DEFAULT 1,
            duration DOUBLE PRECISION DEFAULT 1.0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    pg_conn.execute('''
        CREATE TABLE IF NOT EXISTS user_module_progress (
            user_id INTEGER NOT NULL,
            course_id INTEGER NOT NULL,
            module_id INTEGER NOT NULL,
            completed INTEGER DEFAULT 0,
            completed_at TIMESTAMP DEFAULT NULL,
            PRIMARY KEY(user_id, course_id, module_id)
        )
    ''')
    pg_conn.commit()


def migrate_data():
    if not os.path.exists(SQLITE_PATH):
        print(f"Fichier SQLite introuvable : {SQLITE_PATH}")
        return

    sq_conn = sqlite3.connect(SQLITE_PATH)
    sq_conn.row_factory = sqlite3.Row
    pg_conn = get_db_connection()

    create_postgres_schema(pg_conn)

    # Ordre respectant les clés étrangères
    tables_with_id = [
        "users",
        "courses",
        "assignment_rules",
        "course_assignments",
        "user_consents",
        "oral_evaluations",
        "document_downloads",
        "audit_logs",
        "active_user_pings",
        "course_evaluations",
        "user_course_progress",
        "course_modules",
    ]
    tables_no_id = [
        "user_module_progress",
    ]

    # Vider les tables cibles dans l'ordre inverse avant réimport propre (idempotent)
    for t in reversed(tables_no_id + tables_with_id):
        pg_conn.execute(f'TRUNCATE TABLE "{t}" RESTART IDENTITY CASCADE')
    pg_conn.commit()

    for table in tables_with_id + tables_no_id:
        rows = sq_conn.execute(f'SELECT * FROM "{table}"').fetchall()
        if not rows:
            print(f"[SKIP] {table}: 0 ligne")
            continue

        cols = rows[0].keys()
        quoted_cols = ", ".join(f'"{c}"' for c in cols)
        placeholders = ", ".join(["%s"] * len(cols))
        sql = f'INSERT INTO "{table}" ({quoted_cols}) VALUES ({placeholders})'

        cur = pg_conn.cursor()
        for r in rows:
            values = []
            for c in cols:
                v = r[c]
                # Normaliser les chaînes vides éventuelles sur colonnes numériques/timestamp
                if v == "" and c in ("duration", "qcm_score", "oral_score", "final_score", "max_anciennete_days", "completed_at", "updated_at"):
                    v = None
                values.append(v)
            cur.execute(sql, tuple(values))

        pg_conn.commit()
        print(f"[OK] {table}: {len(rows)} ligne(s) copiée(s)")

    # Réinitialiser toutes les séquences SERIAL
    for table in tables_with_id:
        pg_conn.execute(
            f"SELECT setval(pg_get_serial_sequence('{table}', 'id'), COALESCE((SELECT MAX(id) FROM \"{table}\"), 1), (SELECT COUNT(*) > 0 FROM \"{table}\"))"
        )
    pg_conn.commit()

    # Vérification stricte des comptes de lignes
    print("\n--- Vérification des volumes (SQLite vs PostgreSQL) ---")
    all_ok = True
    for table in tables_with_id + tables_no_id:
        sq_cnt = sq_conn.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]
        pg_cnt = pg_conn.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]
        status = "OK" if sq_cnt == pg_cnt else "MISMATCH"
        if status != "OK":
            all_ok = False
        print(f"  {table:24s} SQLite={sq_cnt:<4d} PostgreSQL={pg_cnt:<4d} [{status}]")

    sq_conn.close()
    pg_conn.close()

    if not all_ok:
        raise RuntimeError("Des écarts de comptage ont été détectés après migration !")
    print("\nMigration terminée avec succès : 100% des données copiées.")


if __name__ == "__main__":
    migrate_data()
