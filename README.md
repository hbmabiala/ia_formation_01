# MALAM'IA — Plateforme Intelligente de Formation SGCI
**Société Générale Côte d'Ivoire (SGCI) — Direction des Ressources Humaines & SGCI Academy**

---

## 1. Présentation Générale

**MALAM'IA** est la solution corporate d'apprentissage augmenté par Intelligence Artificielle conçue pour les collaborateurs de la **Société Générale Côte d'Ivoire**. Elle transforme les politiques bancaires, procédures opérationnelles, documents réglementaires et référentiels métiers en parcours de formation dynamiques, interactifs et auditables.

La solution intègre :
- **Un tuteur pédagogique IA interactif ("MALAM'IA")** capable de dispenser le cours à l'oral (Edge-TTS) et d'animer des sessions questions/réponses contextuelles basées sur le RAG bancaire SGCI.
- **Un moteur de génération documentaire** produisant des supports normés aux standards SGCI (PDF et présentations PPTX) ainsi que des quiz d'évaluation calibrés.
- **Un système de certification rigoureux** combinant épreuve écrite QCM (70%) et soutenance orale argumentée (30%) pour les formations obligatoires assignées.
- **Un cockpit de pilotage RH & Formation (LMS / LXP)** offrant un suivi en temps réel des utilisateurs connectés, du respect des échéances réglementaires à 10 jours ouvrés, et des téléchargements de supports.

---

## 2. Architecture Technique & Fonctionnelle

```
┌────────────────────────────────────────────────────────────────────────┐
│                        FRONTEND (SPA Vanilla JS)                       │
│  - Charte Graphique SGCI & MALAM'IA (Bandeau rouge & noir, typographies) │
│  - Modal de Divulgation IA & Consentement RGPD / Conformité            │
│  - Lecteur de Cours Ergonomique (Contenu d'abord, volet questions)    │
│  - Module d'Évaluation Composite (QCM + Soutenance Orale Audio/Texte)  │
│  - Cockpit Administrateur RH (6 onglets de métriques & export CSV)     │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │ HTTP / REST & Heartbeat Pings (45s)
┌───────────────────────────────────▼────────────────────────────────────┐
│                   BACKEND API (FastAPI / Flask Python)                 │
│  - Gestionnaire de sessions & d'authentification (Tokens Base64)       │
│  - Moteur de calcul des délais ouvrés (10 jours CI + jours fériés)     │
│  - Système de traçabilité, Consentements & Pings actifs (en mémoire)   │
│  - Module d'évaluation orale avec analyse d'argumentation IA          │
└──────────────┬─────────────────────────────┬───────────────────────────┘
               │                             │
┌──────────────▼─────────────┐ ┌─────────────▼───────────────────────────┐
│     PERSISTANCE & DONNÉES  │ │        IA GÉNÉRATIVE & MULTIMÉDIA       │
│  - SQLite (database.db)    │ │  - Google GenAI SDK (Gemini 2.5)        │
│  - ChromaDB (Vecteurs RAG) │ │  - Edge-TTS (Synthèse vocale neurale)   │
│  - Tables d'audit & logs   │ │  - ReportLab / FPDF (PDF) & PPTX        │
└────────────────────────────┘ └─────────────────────────────────────────┘
```

---

## 3. Principales Règles Métier & Conformité Bancaire

### A. Délais d'Accomplissement à 10 Jours Ouvrés (Côte d'Ivoire)
- **Formations Assignées** : Tout collaborateur assigné à une formation obligatoire dispose d'un délai strict de **10 jours ouvrés** à compter de la date d'assignation.
- **Calendrier Bancaire Ivoirien** : Le calcul exclut systématiquement les samedis et dimanches, ainsi que les jours fériés légaux en vigueur en Côte d'Ivoire (1er janvier, Pâques, Lundi de Pâques, Fête du Travail, Ascension, Pentecôte, Fête Nationale du 7 août, Assomption, Toussaint, Fête de la Paix du 15 novembre, Noël, etc.).
- **Formations Publiques / Libres** : Les formations en libre accès ne portent aucune contrainte d'échéance (`due_date = NULL`, `is_overdue = 0`).

### B. Transparence IA & Consentement Collaborateur
- Lors de sa première connexion ou mise à jour des politiques, le collaborateur est soumis à un écran de **Divulgation de l'IA & Consentement**.
- Le passage requiert la validation explicite de 3 engagements :
  1. Utilisation exclusive pour les besoins de formation professionnelle SGCI.
  2. Prise de connaissance du rôle d'assistance pédagogique de l'IA sans prise de décision disciplinaire automatique.
  3. Non-divulgation de données client confidentielles (Secret Bancaire / RGPD).
- Tout consentement est horodaté et historisé dans la table `user_consents`.

### C. Évaluation & Certification (Pondération 70% / 30%)
- **Formations Assignées (Double Épreuve)** :
  - **Épreuve Écrite (QCM)** : Compte pour **70%** de la note finale. Cadré à un maximum de 15 questions à choix multiples.
  - **Épreuve Orale / Soutenance** : Compte pour **30%** de la note finale. Le collaborateur enregistre sa voix ou soumet une argumentation structurée répondant aux questions de mise en situation.
  - **Seuil de Réussite** : La note composite finale $\ge 70\%$ est requise pour la certification.
- **Formations Publiques** : Évaluation à 100% sur QCM (plafonné à 15 questions, seuil 70%).

### D. Norme de Nommage & Archivage Documentaire
- Tous les supports générés respectent la nomenclature SGCI :
  ```
  SGCI_MALAM'IA_[TYPE]_[FORMATION]_[MODULE]_[VERSION]_[DATE].[ext]
  ```
- Les supports sont archivés automatiquement sous :
  ```
  FORMATIONS_ARCHIVES/FORMATION_{id}/SUPPORTS/
  ```

---

## 4. Cockpit de Pilotage RH & Formation : Référentiel Exhaustif des Indicateurs

L'espace de pilotage centralise l'ensemble des métriques d'apprentissage, de conformité réglementaire et d'engagement pour la Direction des Ressources Humaines et les managers.

### 4.1. Indicateurs Clés de Performance — Cockpit Administrateur (Vue d'ensemble)

| Indicateur | Description | Ce qu'il calcule & Source | Formule mathématique | Interprétation & Sens Métier (SGCI) |
| :--- | :--- | :--- | :--- | :--- |
| **Formations créées** | Volume global du catalogue | Nombre total de cours et modules pédagogiques enregistrés dans la plateforme.<br>*Source : table `courses`* | `Total = COUNT(*) (courses)` | **Richesse du catalogue** : Mesure l'exhaustivité de l'offre de formation disponible et le rythme de digitalisation des parcours bancaires. |
| **Formations assignées** | Volume des obligations de formation | Nombre total d'assignations individuelles prescrites aux collaborateurs sous mandat obligatoire.<br>*Source : table `course_assignments`* | `Assignations = COUNT(*) (course_assignments)` | **Périmètre d'obligation** : Quantifie la charge globale de formation réglementaire ou métier prescrite par la DRH aux collaborateurs. |
| **Apprenants en retard** | Alerte rouge de non-conformité réglementaire | Nombre d'assignations obligatoires actives dont la date d'échéance (10 jours ouvrés) est dépassée sans validation de l'évaluation.<br>*Source : table `course_assignments`* | `SUM(is_overdue = 1 ET status NOT IN ('completed', 'passed'))` | **Alerte Audit & Conformité** : Révèle immédiatement les risques de non-conformité bancaire SGCI. Permet d'identifier les collaborateurs nécessitant une relance managériale immédiate. |
| **Taux de complétion** | Taux d'achèvement des parcours obligatoires | Pourcentage des formations assignées ayant été suivies et validées avec succès par les collaborateurs.<br>*Source : tables `course_assignments`, `user_course_progress`* | `(Assignations terminées / max(Total assignations, 1)) * 100` | **Efficacité pédagogique** : Indicateur central de performance de la formation. Un taux élevé démontre l'adhésion des équipes et la clôture effective des plans de développement. |
| **Volume Horaire Total** | Capital temps de formation | Somme en heures de l'ensemble des durées déclarées des formations disponibles dans le catalogue.<br>*Source : table `courses`* | `Heures = SUM(duration)` | **Investissement formation** : Reflète l'effort consenti par la banque dans le développement des compétences et la valorisation du capital humain. |
| **Score moyen examens** | Indice de maîtrise des compétences | Moyenne arithmétique de l'ensemble des scores obtenus par les collaborateurs aux évaluations certificatives (écrit + oral).<br>*Source : table `course_evaluations`* | `Score Moy. = (1/N) * SUM(score_i) avec score = 70% QCM + 30% Oral` | **Qualité d'assimilation** : Démontre la solidité de l'apprentissage. Permet d'évaluer si les formations sont bien comprises et si le niveau d'exigence (seuil de validation à 70%) est atteint. |
| **Répartition par Niveau** | Profilage de difficulté du catalogue | Dénombrement des formations classées par niveau : Débutant, Intermédiaire, Avancé.<br>*Source : colonne `courses.level`* | `COUNT(level) pour chaque niveau` | **Équilibre pédagogique** : Garantit une offre adaptée à tous les profils, de l'intégration des nouveaux collaborateurs jusqu'à l'expertise bancaire pointue. |
| **Formations par Domaine** | Répartition sectorielle (Graphique Donut) | Proportion des formations regroupées par direction ou filière métier (Conformité, Risques, DID, RH, Monétique...).<br>*Source : colonne `courses.domain`* | `(Formations du domaine / Total formations) * 100` | **Alignement stratégique** : Assure que les priorités stratégiques de la banque (ex: conformité, cybersécurité, innovation digitale) sont suffisamment dotées en modules. |

---

### 4.2. Indicateurs Opérationnels par Onglet Spécialisé

#### A. Onglet « Connectés en direct »
* **Indicateur : Sessions actives instantanées**
  * **Description** : Nombre de collaborateurs activement connectés et en cours d'apprentissage sur la plateforme.
  * **Méthode & Source** : Requête sur `active_user_pings` filtrant les pings reçus au cours des **5 dernières minutes** (`last_ping >= datetime('now', '-5 minutes')`).
  * **Formule** : `Connectés = COUNT(DISTINCT user_id) avec pings <= 5min`
  * **Interprétation** : Mesure l'adoption en temps réel et l'intensité d'utilisation en direct de la plateforme par le réseau SGCI.

#### B. Onglet « Activité par Formation »
Pour chaque formation individuelle du catalogue, la table fournit :
* **Inscrits** : Nombre total de collaborateurs assignés à la formation (`COUNT(ca.user_id)`).
* **Actifs** : Nombre d'apprenants ayant démarré la lecture ou la présentation (`COUNT(ucp.user_id)` avec progression > 0).
* **Direct** : Apprenants actuellement connectés en temps réel sur ce cours précis (`pings <= 5min`).
* **Progression moyenne** : Pourcentage moyen d'avancement des inscrits sur les diapositives (`AVG(progress_percent)`).
* **Taux de complétion** : `(Terminés / max(Inscrits, 1)) * 100`.
* **Taux d'abandon** : `max(0, 100% - Taux de complétion - (Actifs / Inscrits) * 100)`.
  * **Interprétation** : Permet de détecter les formations présentant une friction pédagogique, un décrochage anormal ou une complexité excessive afin de les réajuster.

#### C. Onglet « Téléchargements »
* **Indicateurs : Total, Aujourd'hui, Cette semaine, Ce mois**
  * **Description** : Nombre de téléchargements des supports de cours officiels archivés (fiches de synthèse PDF et diaporamas PPTX).
  * **Formule** : Total cumulé filtré par fenêtres temporelles (`date(downloaded_at) = date('now')`, intervalle de 7 jours, intervalle de 30 jours).
  * **Interprétation** : Évalue l'usage des supports hors-ligne sur le terrain et la constitution de bases documentaires locales par les conseillers et managers.

#### D. Onglet « Alertes & Retards »
* **Indicateur : Jours de retard par collaborateur**
  * **Description** : Calcul précis du dépassement de l'échéance des 10 jours ouvrés (excluant week-ends et jours fériés ivoiriens).
  * **Formule** : `Jours de retard = CAST(ROUND(JULIANDAY('now') - JULIANDAY(due_date)) AS INTEGER)`
  * **Interprétation** : Hiérarchise l'urgence des relances managériales (+1j relance automatique, +5j relance N+1, +10j escalade DRH).
  * **Action intégrée** : Bouton **« Voir formation »** permettant à l'administrateur d'ouvrir instantanément la modale d'aperçu du module pour vérifier son contenu.

---

### 4.3. Indicateurs du Tableau de Bord Collaborateur (Espace Apprenant)

| Indicateur | Description | Ce qu'il calcule & Source | Formule mathématique | Sens Métier (Collaborateur) |
| :--- | :--- | :--- | :--- | :--- |
| **Formations assignées** | Mon plan obligatoire | Nombre total de cours obligatoires prescrits au collaborateur connecté. | `COUNT(assignations) de l'utilisateur` | **Charge de formation** : Indique le volume global des obligations à honorer dans le cadre de son poste. |
| **Formations en cours** | Lectures entamées | Formations commencées (slides visualisées) mais dont l'évaluation finale n'est pas encore passée. | `SUM(status IN ('in_progress', 'assigned') ET passed != 1)` | **En cours de traitement** : Rappelle les formations ouvertes à finaliser rapidement avant l'échéance. |
| **Formations validées** | Certifications obtenues | Formations réussies avec note composite à l'examen >= 70%. | `SUM(status = 'completed' OU passed = 1)` | **Conformité & Réussite** : Valorise les compétences validées et sécurise la conformité du collaborateur. |
| **Progression moyenne** | Avancement global individuel | Moyenne du pourcentage d'avancement sur l'ensemble des formations assignées. | `(1/M) * SUM(Progression_i) (Validé = 100%)` | **Visibilité sur l'effort** : Permet au collaborateur de mesurer d'un seul coup d'œil son niveau d'avancement global. |
| **Bannière d'alerte retard** | Alerte d'échéance dépassée | S'affiche en rouge vif si au moins une formation dépasse le délai des 10 jours ouvrés. | `Affichage si SUM(is_overdue = 1 ET passed != 1) > 0` | **Urgence apprenant** : Signale au collaborateur qu'il doit finaliser son cours et passer son évaluation sans délai. |

---

### 4.4. Export Pilotage RH (Extraction CSV)
Le bouton **« Exporter Pilotage (CSV) »** génère instantanément un export structuré contenant les matricules, noms, directions, titres de cours, statuts, dates d'assignation, échéances, scores d'examens et retards pour intégration directe dans les reportings de la Direction des Ressources Humaines.

---

## 5. Comptes de démonstration / développement

Pour tester et évaluer la solution en environnement de développement ou de démonstration, utilisez les comptes préconfigurés ci-dessous.

> [!IMPORTANT]
> Conformément aux standards de sécurité bancaire SGCI, aucun mot de passe n'est affiché en clair ni pré-rempli dans l'interface utilisateur de connexion.

| Rôle | Nom / Profil | Identifiant (Matricule) | Mot de passe | Description & Périmètre |
| :--- | :--- | :--- | :--- | :--- |
| **Administrateur RH** | Responsable Formation SGCI | `ADMIN001` | `admin123` | Accès complet au Cockpit de pilotage, création de formations, suivi des retards, timeline collaborateurs et export CSV. |
| **Apprenant (Assigné)** | Collaborateur Réseau Bancaire | `MAT001` | `pass123` | Parcours obligatoire avec échéance de 10 jours ouvrés, double évaluation (QCM 70% + Oral 30%). |
| **Apprenant (Libre)** | Conseiller Clientèle SGCI | `MAT002` | `pass123` | Consultation libre des modules, supports téléchargeables et QCM de validation. |

---

## 6. Installation & Démarrage

### Prérequis
- Python 3.10+
- Clé d'API Google Gemini configurée dans le fichier `.env` (`GEMINI_API_KEY=...`)

### Lancement du Serveur
```powershell
# Installation des dépendances
pip install -r requirements.txt

# Lancement du serveur backend MALAM'IA (port 8092)
python server.py
```

Accédez ensuite à l'application web depuis votre navigateur :
```
http://localhost:8092
```

### Exécution de la Suite de Tests Automatisés
Pour vérifier l'ensemble des 12 cas de validation (conformité des délais ouvrés, traçabilité des consentements, pondération 70/30, sécurisation de la connexion, pings actifs, etc.) :
```powershell
python test_malamia.py
```
