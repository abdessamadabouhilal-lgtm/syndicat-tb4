-- Schéma de base de données pour le Système de Gestion Syndicale TB4

-- Table des immeubles
CREATE TABLE IF NOT EXISTS immeubles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT UNIQUE NOT NULL,
    nom TEXT NOT NULL,
    nombre_appartements INTEGER NOT NULL,
    adresse TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Table des appartements
CREATE TABLE IF NOT EXISTS appartements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    immeuble_id INTEGER NOT NULL,
    numero TEXT NOT NULL,
    etage INTEGER,
    superficie REAL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (immeuble_id) REFERENCES immeubles(id),
    UNIQUE(immeuble_id, numero)
);

-- Table des utilisateurs (admin et propriétaires)
CREATE TABLE IF NOT EXISTS utilisateurs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK(role IN ('admin', 'proprietaire', 'gestionnaire')),
    nom TEXT,
    prenom TEXT,
    email TEXT,
    telephone TEXT,
    contact_urgence TEXT,
    actif INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP
);

-- Table des propriétaires (informations détaillées)
CREATE TABLE IF NOT EXISTS proprietaires (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    utilisateur_id INTEGER UNIQUE,
    appartement_id INTEGER NOT NULL,
    nom TEXT NOT NULL,
    prenom TEXT NOT NULL,
    date_acquisition DATE,
    telephone TEXT,
    email TEXT,
    contact_urgence TEXT,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (utilisateur_id) REFERENCES utilisateurs(id),
    FOREIGN KEY (appartement_id) REFERENCES appartements(id)
);

-- Table des paiements
CREATE TABLE IF NOT EXISTS paiements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    proprietaire_id INTEGER NOT NULL,
    appartement_id INTEGER NOT NULL,
    montant REAL NOT NULL,
    type TEXT NOT NULL CHECK(type IN ('mensuel', 'annuel')),
    mois INTEGER,
    annee INTEGER NOT NULL,
    date_paiement DATE NOT NULL,
    mode_paiement TEXT,
    reference TEXT,
    notes TEXT,
    created_by INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (proprietaire_id) REFERENCES proprietaires(id),
    FOREIGN KEY (appartement_id) REFERENCES appartements(id),
    FOREIGN KEY (created_by) REFERENCES utilisateurs(id)
);

-- Table des dépenses
CREATE TABLE IF NOT EXISTS depenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    categorie TEXT NOT NULL,
    description TEXT NOT NULL,
    montant REAL NOT NULL,
    date_depense DATE NOT NULL,
    fournisseur TEXT,
    reference TEXT,
    immeuble_id INTEGER,
    notes TEXT,
    created_by INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (immeuble_id) REFERENCES immeubles(id),
    FOREIGN KEY (created_by) REFERENCES utilisateurs(id)
);

-- Table des projets
CREATE TABLE IF NOT EXISTS projets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    titre TEXT NOT NULL,
    description TEXT,
    budget_prevu REAL,
    budget_utilise REAL DEFAULT 0,
    statut TEXT DEFAULT 'en_cours' CHECK(statut IN ('planifie', 'en_cours', 'termine', 'annule')),
    date_debut DATE,
    date_fin DATE,
    immeuble_id INTEGER,
    created_by INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (immeuble_id) REFERENCES immeubles(id),
    FOREIGN KEY (created_by) REFERENCES utilisateurs(id)
);

-- Table des documents
CREATE TABLE IF NOT EXISTS documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    titre TEXT NOT NULL,
    type TEXT NOT NULL CHECK(type IN ('pv', 'releve_bancaire', 'rapport', 'autre')),
    fichier_path TEXT NOT NULL,
    date_document DATE,
    description TEXT,
    immeuble_id INTEGER,
    uploaded_by INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (immeuble_id) REFERENCES immeubles(id),
    FOREIGN KEY (uploaded_by) REFERENCES utilisateurs(id)
);

-- Table des annonces
CREATE TABLE IF NOT EXISTS annonces (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    titre TEXT NOT NULL,
    contenu TEXT NOT NULL,
    type TEXT DEFAULT 'info' CHECK(type IN ('info', 'urgent', 'service')),
    date_debut DATE NOT NULL,
    date_fin DATE,
    immeuble_id INTEGER,
    actif INTEGER DEFAULT 1,
    created_by INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (immeuble_id) REFERENCES immeubles(id),
    FOREIGN KEY (created_by) REFERENCES utilisateurs(id)
);

-- Table du personnel
CREATE TABLE IF NOT EXISTS personnel (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nom TEXT NOT NULL,
    prenom TEXT NOT NULL,
    fonction TEXT NOT NULL,
    telephone TEXT,
    email TEXT,
    contact_urgence TEXT,
    date_embauche DATE,
    salaire REAL,
    actif INTEGER DEFAULT 1,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Table des services du syndicat
CREATE TABLE IF NOT EXISTS services (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    titre TEXT NOT NULL,
    description TEXT,
    contact TEXT,
    telephone TEXT,
    email TEXT,
    horaires TEXT,
    actif INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Table des relances
CREATE TABLE IF NOT EXISTS relances (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    proprietaire_id INTEGER NOT NULL,
    type TEXT NOT NULL CHECK(type IN ('premiere', 'deuxieme', 'finale')),
    montant_du REAL NOT NULL,
    date_envoi DATE NOT NULL,
    date_limite DATE,
    statut TEXT DEFAULT 'envoyee' CHECK(statut IN ('envoyee', 'regle', 'en_attente')),
    notes TEXT,
    created_by INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (proprietaire_id) REFERENCES proprietaires(id),
    FOREIGN KEY (created_by) REFERENCES utilisateurs(id)
);

-- Table des permissions pour les gestionnaires
CREATE TABLE IF NOT EXISTS permissions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    utilisateur_id INTEGER UNIQUE NOT NULL,
    immeubles INTEGER DEFAULT 0,
    proprietaires INTEGER DEFAULT 0,
    finances INTEGER DEFAULT 0,
    personnel INTEGER DEFAULT 0,
    annonces INTEGER DEFAULT 0,
    utilisateurs INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (utilisateur_id) REFERENCES utilisateurs(id)
);

-- Index pour améliorer les performances
CREATE INDEX IF NOT EXISTS idx_appartements_immeuble ON appartements(immeuble_id);
CREATE INDEX IF NOT EXISTS idx_proprietaires_appartement ON proprietaires(appartement_id);
CREATE INDEX IF NOT EXISTS idx_paiements_proprietaire ON paiements(proprietaire_id);
CREATE INDEX IF NOT EXISTS idx_paiements_annee ON paiements(annee);
CREATE INDEX IF NOT EXISTS idx_depenses_date ON depenses(date_depense);
CREATE INDEX IF NOT EXISTS idx_annonces_actif ON annonces(actif);
CREATE INDEX IF NOT EXISTS idx_permissions_user ON permissions(utilisateur_id);