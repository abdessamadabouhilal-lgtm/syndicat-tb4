# 🔐 Informations d'Accès - Système de Gestion Syndicale TB4

## 🌐 URL d'Accès

**Application Web**: https://5050-9ed35029-d355-43c8-bf38-3d400e6dfc6b.proxy.daytona.works

## 👤 Comptes de Démonstration

### Compte Administrateur
```
Utilisateur: admin
Mot de passe: admin123
```

**Accès complet à:**
- Gestion des immeubles et appartements
- Gestion des propriétaires
- Gestion financière (paiements et dépenses)
- Gestion du personnel
- Création et gestion des annonces
- Génération de rapports
- Export de données

### Comptes Propriétaires (Exemples)

#### GH1 - Appartement 01
```
Utilisateur: GH1_01
Mot de passe: demo123
Propriétaire: Mohammed Alami
```

#### GH1 - Appartement 02
```
Utilisateur: GH1_02
Mot de passe: demo123
Propriétaire: Fatima Bennani
```

#### GH2 - Appartement 01
```
Utilisateur: GH2_01
Mot de passe: demo123
Propriétaire: Ahmed Chakir
```

#### GH2 - Appartement 05
```
Utilisateur: GH2_05
Mot de passe: demo123
Propriétaire: Amina Idrissi
```

#### GH3 - Appartement 10
```
Utilisateur: GH3_10
Mot de passe: demo123
Propriétaire: Youssef Fassi
```

#### GH3 - Appartement 15
```
Utilisateur: GH3_15
Mot de passe: demo123
Propriétaire: Khadija Ghazi
```

#### GH4 - Appartement 20
```
Utilisateur: GH4_20
Mot de passe: demo123
Propriétaire: Omar Hamdi
```

#### GH4 - Appartement 25
```
Utilisateur: GH4_25
Mot de passe: demo123
Propriétaire: Salma Jabri
```

#### GH5 - Appartement 30
```
Utilisateur: GH5_30
Mot de passe: demo123
Propriétaire: Karim Kettani
```

#### GH5 - Appartement 35
```
Utilisateur: GH5_35
Mot de passe: demo123
Propriétaire: Nadia Lahlou
```

## 📊 Données de Démonstration Incluses

### Propriétaires
- **10 propriétaires** répartis sur les 5 immeubles
- Informations complètes (nom, téléphone, email, contact d'urgence)
- Comptes utilisateurs actifs

### Paiements
- **85 paiements** enregistrés pour l'année 2024
- Différents modes de paiement (Espèces, Chèque, Virement, Carte)
- Références et dates variées
- Taux de paiement entre 50% et 100% selon les propriétaires

### Dépenses
- **8 dépenses** enregistrées
- Catégories variées (Entretien, Réparation, Électricité, Sécurité, etc.)
- Montants réalistes
- Références fournisseurs

### Personnel
- **4 employés** enregistrés
- Fonctions: Gardien, Agent de Sécurité, Agent d'Entretien, Jardinier
- Informations complètes avec contacts d'urgence

### Annonces
- **4 annonces** actives
- Types variés (Info, Urgent, Service)
- Dates de validité définies

## 🏢 Structure des Immeubles

### GH1 - 41 appartements
- 2 propriétaires enregistrés (Apt 01, 02)
- 39 appartements disponibles

### GH2 - 41 appartements
- 2 propriétaires enregistrés (Apt 01, 05)
- 39 appartements disponibles

### GH3 - 41 appartements
- 2 propriétaires enregistrés (Apt 10, 15)
- 39 appartements disponibles

### GH4 - 53 appartements
- 2 propriétaires enregistrés (Apt 20, 25)
- 51 appartements disponibles

### GH5 - 53 appartements
- 2 propriétaires enregistrés (Apt 30, 35)
- 51 appartements disponibles

**Total: 229 appartements**

## 💰 Informations Financières

### Cotisations
- **Mensuelle**: 300 Dh
- **Annuelle**: 3,600 Dh
- **Année fiscale**: 1er janvier au 31 décembre

### Statistiques 2024 (Données de démo)
- **Recettes**: ~25,500 Dh (85 paiements × 300 Dh)
- **Dépenses**: ~43,500 Dh
- **Taux de recouvrement**: ~3% (10 propriétaires sur 229)

## 🎯 Fonctionnalités à Tester

### En tant qu'Administrateur
1. ✅ Consulter le tableau de bord
2. ✅ Voir les statistiques financières
3. ✅ Gérer les immeubles et appartements
4. ✅ Ajouter/modifier des propriétaires
5. ✅ Enregistrer des paiements
6. ✅ Ajouter des dépenses
7. ✅ Gérer le personnel
8. ✅ Créer des annonces
9. ✅ Exporter des données en CSV
10. ✅ Imprimer des rapports

### En tant que Propriétaire
1. ✅ Consulter son tableau de bord
2. ✅ Voir son statut de paiement
3. ✅ Consulter l'historique des paiements
4. ✅ Voir le calendrier annuel
5. ✅ Lire les annonces
6. ✅ Imprimer son historique

## 🔧 Support Technique

### Navigateurs Recommandés
- Google Chrome (dernière version)
- Mozilla Firefox (dernière version)
- Safari (dernière version)
- Microsoft Edge (dernière version)

### Résolution Minimale
- Desktop: 1280x720
- Tablette: 768x1024
- Mobile: 375x667

### Compatibilité
- ✅ Responsive design
- ✅ Compatible mobile
- ✅ Impression optimisée
- ✅ Export CSV/PDF

## 📝 Notes Importantes

1. **Sécurité**: Les mots de passe sont hashés avec Werkzeug
2. **Sessions**: Timeout automatique après 2 heures d'inactivité
3. **Base de données**: SQLite (syndicat.db)
4. **Sauvegarde**: Pensez à sauvegarder régulièrement la base de données

## 🚀 Démarrage Rapide

1. Accédez à l'URL de l'application
2. Connectez-vous avec le compte admin
3. Explorez le tableau de bord
4. Testez les différentes fonctionnalités
5. Déconnectez-vous et testez un compte propriétaire

## 📞 Contact

Pour toute question ou assistance, référez-vous aux fichiers:
- `README.md` - Documentation technique
- `GUIDE_UTILISATEUR.md` - Guide d'utilisation détaillé

---

**Système développé pour le Syndicat TB4**
**Version 1.0.0 - Décembre 2024**