from datetime import datetime, timedelta
from db import get_db_connection

conn = get_db_connection()

# 1. Comptes de test documentés dans README
conn.execute('''
    INSERT INTO users (matricule, password, nom, prenom, email, poste, direction, role, statut_contrat, date_embauche)
    VALUES ('MAT001', 'pass123', 'KOUASSI', 'Yves', 'y.kouassi@sgci.ci', 'Conseiller Clientèle', 'Réseau Agences', 'user', 'CDI', '2025-03-01')
    ON CONFLICT (matricule) DO NOTHING
''')
conn.execute('''
    INSERT INTO users (matricule, password, nom, prenom, email, poste, direction, role, statut_contrat, date_embauche)
    VALUES ('MAT002', 'pass123', 'AKE', 'Marc', 'm.ake@sgci.ci', 'Analyste Crédit', 'Direction Engagements', 'user', 'CDI', '2025-06-15')
    ON CONFLICT (matricule) DO NOTHING
''')

# 2. Formations bancaires SGCI
conn.execute('''
    INSERT INTO courses (id, title, "desc", domain, duration, level, visibility)
    VALUES (101, 'Conformité Bancaire & LCB-FT', 'Maîtrise des directives prudentielles et lutte anti-blanchiment SGCI', 'Conformité', 2.0, 'Débutant', 'assigned')
    ON CONFLICT (id) DO NOTHING
''')
conn.execute('''
    INSERT INTO courses (id, title, "desc", domain, duration, level, visibility)
    VALUES (102, 'Gestion des Risques Opérationnels', 'Dispositif de maîtrise et de surveillance des risques bancaires', 'Risques', 3.0, 'Intermédiaire', 'assigned')
    ON CONFLICT (id) DO NOTHING
''')
conn.execute('''
    INSERT INTO courses (id, title, "desc", domain, duration, level, visibility)
    VALUES (103, 'Secret Professionnel & Éthique SGCI', 'Protection des données clients et déontologie bancaire', 'Éthique', 1.5, 'Débutant', 'public')
    ON CONFLICT (id) DO NOTHING
''')

u1 = conn.execute("SELECT id FROM users WHERE matricule='MAT001'").fetchone()['id']
u2 = conn.execute("SELECT id FROM users WHERE matricule='MAT002'").fetchone()['id']

now = datetime.now()
d_plus_7 = (now + timedelta(days=7)).strftime('%Y-%m-%d 23:59:59')
d_minus_3 = (now - timedelta(days=3)).strftime('%Y-%m-%d 23:59:59')

# 3. Assignations
conn.execute('''
    INSERT INTO course_assignments (user_id, course_id, assigned_by, status, due_date, is_overdue, qcm_score, oral_score, final_score, passed, completed_at)
    VALUES (%s, 101, 1, 'passed', %s, 0, 85.0, 80.0, 83.5, 1, %s)
    ON CONFLICT (user_id, course_id) DO UPDATE SET
        assigned_by = EXCLUDED.assigned_by,
        status = EXCLUDED.status,
        due_date = EXCLUDED.due_date,
        is_overdue = EXCLUDED.is_overdue,
        qcm_score = EXCLUDED.qcm_score,
        oral_score = EXCLUDED.oral_score,
        final_score = EXCLUDED.final_score,
        passed = EXCLUDED.passed,
        completed_at = EXCLUDED.completed_at
''', (u1, d_plus_7, now.strftime('%Y-%m-%d %H:%M:%S')))

conn.execute('''
    INSERT INTO course_assignments (user_id, course_id, assigned_by, status, due_date, is_overdue, qcm_score)
    VALUES (%s, 102, 1, 'in_progress', %s, 0, 70.0)
    ON CONFLICT (user_id, course_id) DO UPDATE SET
        assigned_by = EXCLUDED.assigned_by,
        status = EXCLUDED.status,
        due_date = EXCLUDED.due_date,
        is_overdue = EXCLUDED.is_overdue,
        qcm_score = EXCLUDED.qcm_score
''', (u1, d_plus_7))

conn.execute('''
    INSERT INTO course_assignments (user_id, course_id, assigned_by, status, due_date, is_overdue)
    VALUES (%s, 101, 1, 'assigned', %s, 0)
    ON CONFLICT (user_id, course_id) DO UPDATE SET
        assigned_by = EXCLUDED.assigned_by,
        status = EXCLUDED.status,
        due_date = EXCLUDED.due_date,
        is_overdue = EXCLUDED.is_overdue
''', (u2, d_plus_7))

# 4. Progression & Évaluations
conn.execute('''
    INSERT INTO user_course_progress (user_id, course_id, current_slide, total_slides, progress_percent, completed_training)
    VALUES (%s, 101, 10, 10, 100, 1)
    ON CONFLICT (user_id, course_id) DO UPDATE SET
        current_slide = EXCLUDED.current_slide,
        total_slides = EXCLUDED.total_slides,
        progress_percent = EXCLUDED.progress_percent,
        completed_training = EXCLUDED.completed_training
''', (u1,))
conn.execute('''
    INSERT INTO user_course_progress (user_id, course_id, current_slide, total_slides, progress_percent, completed_training)
    VALUES (%s, 102, 4, 10, 40, 0)
    ON CONFLICT (user_id, course_id) DO UPDATE SET
        current_slide = EXCLUDED.current_slide,
        total_slides = EXCLUDED.total_slides,
        progress_percent = EXCLUDED.progress_percent,
        completed_training = EXCLUDED.completed_training
''', (u1,))

conn.execute('''
    INSERT INTO course_evaluations (user_id, course_id, score, passed, correct_answers, total_questions)
    VALUES (%s, 101, 85.0, 1, 13, 15)
''', (u1,))

conn.execute('''
    INSERT INTO oral_evaluations (course_id, user_id, transcript, score_oral, feedback)
    VALUES (101, %s, 'Argumentation claire et respect du secret bancaire SGCI.', 80.0, 'Validation complète.')
''', (u1,))

# 5. Téléchargements
conn.execute('''
    INSERT INTO document_downloads (user_id, course_id, module_id, doc_type, filename)
    VALUES (%s, 101, 1, 'PDF', 'SGCI_MALAM''IA_SUPPORT_COURS_CONFORMITE_M1_V1.pdf')
''', (u1,))
conn.execute('''
    INSERT INTO document_downloads (user_id, course_id, module_id, doc_type, filename)
    VALUES (%s, 102, 1, 'PPTX', 'SGCI_MALAM''IA_PRESENTATION_RISQUES_M1_V1.pptx')
''', (u1,))

conn.execute("SELECT setval(pg_get_serial_sequence('courses', 'id'), COALESCE((SELECT MAX(id) FROM courses), 1), true)")
conn.commit()
conn.close()
print("Données de démonstration et de pilotage initialisées avec succès.")
