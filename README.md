# Système de Gestion Syndicale TB4 - Documentation

## 🏢 Vue d'ensemble

Système complet de gestion pour le syndicat TB4 comprenant 5 immeubles (GH1-GH5) avec un total de 229 appartements.

## 📋 Caractéristiques Principales

### Architecture Multi-Immeubles
- **GH1**: 41 appartements
- **GH2**: 41 appartements
- **GH3**: 41 appartements
- **GH4**: 53 appartements
- **GH5**: 53 appartements
- **Total**: 229 appartements

### Système d'Authentification
- Authentification multi-niveaux (Admin / Propriétaire)
- Gestion sécurisée des sessions
- Mots de passe hashés avec Werkzeug

### Gestion des Propriétaires
- Base de données complète des propriétaires
- Informations détaillées par appartement
- Contacts d'urgence
- Historique d'acquisition
- Création de comptes utilisateurs

### Système Financier
- Historique depuis septembre 2023
- Cotisations: 300 Dh/mois, 3,600 Dh/an
- Année fiscale: 1er janvier au 31 décembre
- Gestion des paiements (mensuel/annuel)
- Suivi des dépenses par catégorie
- Gestion des projets
- Rapports financiers détaillés

### Communication
- Système d'annonces (Info, Urgent, Service)
- Annonces par immeuble ou globales
- Gestion des dates de validité
- Interface propriétaire pour consultation

### Gestion du Personnel
- Enregistrement des employés
- Informations de contact
- Contacts d'urgence
- Suivi des fonctions et salaires

## 🚀 Installation et Démarrage

### Prérequis
```bash
Python 3.11+
Flask 3.0.0
Flask-Login 0.6.3
```

### Installation
```bash
cd syndicat_tb4
pip install -r requirements.txt
```

### Lancement
```bash
python app.py
```

L'application sera accessible sur `http://localhost:5000`

## 🔐 Accès par Défaut

### Compte Administrateur
- **Utilisateur**: `admin`
- **Mot de passe**: `admin123`

### Comptes Propriétaires
Les comptes propriétaires sont créés par l'administrateur avec:
- **Format username**: `{immeuble_id}_{numero_appartement}`
- **Mot de passe par défaut**: `proprietaire123`

## 📊 Structure de la Base de Données

### Tables Principales
- `immeubles`: Informations des 5 immeubles
- `appartements`: 229 appartements avec numéros et étages
- `utilisateurs`: Comptes admin et propriétaires
- `proprietaires`: Informations détaillées des propriétaires
- `paiements`: Historique complet des paiements
- `depenses`: Suivi des dépenses du syndicat
- `projets`: Gestion des projets
- `personnel`: Base de données du personnel
- `annonces`: Système de communication
- `documents`: Gestion documentaire
- `services`: Services du syndicat
- `relances`: Lettres de relance

## 🎨 Interface Utilisateur

### Interface Administrateur
- **Tableau de bord**: Vue d'ensemble avec statistiques
- **Immeubles**: Gestion des 5 immeubles et appartements
- **Propriétaires**: Base de données complète
- **Finances**: Paiements, dépenses, rapports
- **Personnel**: Gestion des employés
- **Annonces**: Système de communication

### Interface Propriétaire
- **Tableau de bord**: Statut personnel et annonces
- **Mes Paiements**: Historique et calendrier
- **Informations**: Coordonnées et appartement

## 💰 Système de Cotisations

### Tarifs
- **Mensuel**: 300 Dh/mois
- **Annuel**: 3,600 Dh/an

### Modes de Paiement
- Espèces
- Chèque
- Virement bancaire
- Carte bancaire

### Année Fiscale
Du 1er janvier au 31 décembre

## 📱 Fonctionnalités

### Pour l'Administrateur
✅ Gestion complète des immeubles et appartements
✅ Ajout/modification des propriétaires
✅ Enregistrement des paiements
✅ Suivi des dépenses
✅ Gestion du personnel
✅ Création d'annonces
✅ Génération de rapports
✅ Export CSV des données
✅ Impression des documents

### Pour les Propriétaires
✅ Consultation du statut de paiement
✅ Historique complet des paiements
✅ Calendrier annuel des cotisations
✅ Accès aux annonces
✅ Visualisation des informations personnelles

## 🔧 Technologies Utilisées

### Backend
- **Flask**: Framework web Python
- **SQLite**: Base de données
- **Flask-Login**: Gestion des sessions
- **Werkzeug**: Sécurité et hashage

### Frontend
- **HTML5/CSS3**: Interface moderne
- **JavaScript**: Interactivité
- **Design Responsive**: Compatible mobile/tablette/desktop

### Bibliothèques
- **PyPDF2**: Traitement PDF
- **ReportLab**: Génération de documents
- **python-dateutil**: Gestion des dates
- **openpyxl**: Export Excel

## 📈 Statistiques et Rapports

### Tableaux de Bord
- Statistiques financières en temps réel
- Taux de recouvrement
- Propriétaires en retard
- Répartition par immeuble

### Exports
- Export CSV des paiements
- Export CSV des propriétaires
- Impression des rapports
- Génération de documents PDF

## 🔒 Sécurité

- Authentification sécurisée
- Mots de passe hashés
- Sessions avec timeout
- Contrôle d'accès par rôle
- Protection CSRF

## 📞 Support

Pour toute question ou assistance, contactez l'administrateur du système.

## 📝 Notes de Version

**Version 1.0.0** - Décembre 2024
- Système complet de gestion syndicale
- Interface admin et propriétaire
- Gestion financière complète
- Système de communication
- Base de données initialisée avec 5 immeubles et 229 appartements

---

© 2024 Syndicat TB4 - Tous droits réservés