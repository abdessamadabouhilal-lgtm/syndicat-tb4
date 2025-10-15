"""
Script pour ajouter des données de démonstration au système
"""
import sqlite3
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash
import random

def add_demo_data():
    conn = sqlite3.connect('syndicat.db')
    cursor = conn.cursor()
    
    try:
        print("Ajout des données de démonstration...")
        
        # Ajouter quelques propriétaires de démonstration
        demo_proprietaires = [
            (1, '01', 'Alami', 'Mohammed', '2020-01-15', '+212 6 12 34 56 78', 'mohammed.alami@email.com', 'Fatima Alami +212 6 98 76 54 32'),
            (1, '02', 'Bennani', 'Fatima', '2019-06-20', '+212 6 23 45 67 89', 'fatima.bennani@email.com', 'Hassan Bennani +212 6 87 65 43 21'),
            (2, '01', 'Chakir', 'Ahmed', '2021-03-10', '+212 6 34 56 78 90', 'ahmed.chakir@email.com', 'Amina Chakir +212 6 76 54 32 10'),
            (2, '05', 'Idrissi', 'Amina', '2020-09-05', '+212 6 45 67 89 01', 'amina.idrissi@email.com', 'Youssef Idrissi +212 6 65 43 21 09'),
            (3, '10', 'Fassi', 'Youssef', '2019-12-01', '+212 6 56 78 90 12', 'youssef.fassi@email.com', 'Khadija Fassi +212 6 54 32 10 98'),
            (3, '15', 'Ghazi', 'Khadija', '2021-07-18', '+212 6 67 89 01 23', 'khadija.ghazi@email.com', 'Omar Ghazi +212 6 43 21 09 87'),
            (4, '20', 'Hamdi', 'Omar', '2020-04-22', '+212 6 78 90 12 34', 'omar.hamdi@email.com', 'Salma Hamdi +212 6 32 10 98 76'),
            (4, '25', 'Jabri', 'Salma', '2019-11-30', '+212 6 89 01 23 45', 'salma.jabri@email.com', 'Karim Jabri +212 6 21 09 87 65'),
            (5, '30', 'Kettani', 'Karim', '2021-02-14', '+212 6 90 12 34 56', 'karim.kettani@email.com', 'Nadia Kettani +212 6 10 98 76 54'),
            (5, '35', 'Lahlou', 'Nadia', '2020-08-08', '+212 6 01 23 45 67', 'nadia.lahlou@email.com', 'Rachid Lahlou +212 6 09 87 65 43'),
        ]
        
        for immeuble_id, numero, nom, prenom, date_acq, tel, email, contact in demo_proprietaires:
            # Trouver l'appartement
            cursor.execute("SELECT id FROM appartements WHERE immeuble_id = ? AND numero = ?", 
                          (immeuble_id, numero))
            result = cursor.fetchone()
            
            if result:
                appartement_id = result[0]
                
                # Créer un compte utilisateur
                username = f"GH{immeuble_id}_{numero}"
                password_hash = generate_password_hash('demo123')
                
                cursor.execute("""
                    INSERT INTO utilisateurs (username, password_hash, role, nom, prenom, email, telephone, contact_urgence)
                    VALUES (?, ?, 'proprietaire', ?, ?, ?, ?, ?)
                """, (username, password_hash, nom, prenom, email, tel, contact))
                
                utilisateur_id = cursor.lastrowid
                
                # Créer le propriétaire
                cursor.execute("""
                    INSERT INTO proprietaires (utilisateur_id, appartement_id, nom, prenom, 
                                             date_acquisition, telephone, email, contact_urgence)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (utilisateur_id, appartement_id, nom, prenom, date_acq, tel, email, contact))
                
                proprietaire_id = cursor.lastrowid
                
                print(f"✓ Propriétaire ajouté: {prenom} {nom} - GH{immeuble_id} Apt {numero}")
                
                # Ajouter des paiements pour 2024
                annee = 2024
                mois_payes = random.randint(6, 12)  # Entre 6 et 12 mois payés
                
                for mois in range(1, mois_payes + 1):
                    date_paiement = datetime(annee, mois, random.randint(1, 28))
                    mode = random.choice(['Espèces', 'Chèque', 'Virement', 'Carte'])
                    reference = f"REF{annee}{mois:02d}{random.randint(1000, 9999)}"
                    
                    cursor.execute("""
                        INSERT INTO paiements (proprietaire_id, appartement_id, montant, type, 
                                             mois, annee, date_paiement, mode_paiement, reference, created_by)
                        VALUES (?, ?, 300, 'mensuel', ?, ?, ?, ?, ?, 1)
                    """, (proprietaire_id, appartement_id, mois, annee, 
                          date_paiement.strftime('%Y-%m-%d'), mode, reference))
                
                print(f"  → {mois_payes} paiements ajoutés pour 2024")
        
        # Ajouter quelques dépenses
        depenses = [
            ('Entretien', 'Nettoyage des parties communes', 5000, '2024-01-15', 'Société Clean Pro', 'FACT-2024-001', None),
            ('Réparation', 'Réparation ascenseur GH1', 12000, '2024-02-20', 'Ascenseurs Maroc', 'FACT-2024-002', 1),
            ('Électricité', 'Facture électricité parties communes', 3500, '2024-03-10', 'LYDEC', 'ELEC-2024-001', None),
            ('Sécurité', 'Système de surveillance', 8000, '2024-04-05', 'SecuriTech', 'FACT-2024-003', None),
            ('Jardinage', 'Entretien espaces verts', 2500, '2024-05-12', 'Green Garden', 'FACT-2024-004', None),
            ('Eau', 'Facture eau parties communes', 2000, '2024-06-08', 'LYDEC', 'EAU-2024-001', None),
            ('Entretien', 'Peinture hall d\'entrée GH2', 6500, '2024-07-15', 'Peinture Pro', 'FACT-2024-005', 2),
            ('Réparation', 'Réparation portail GH3', 4000, '2024-08-20', 'Métallerie Moderne', 'FACT-2024-006', 3),
        ]
        
        for categorie, description, montant, date, fournisseur, ref, immeuble_id in depenses:
            cursor.execute("""
                INSERT INTO depenses (categorie, description, montant, date_depense, 
                                    fournisseur, reference, immeuble_id, created_by)
                VALUES (?, ?, ?, ?, ?, ?, ?, 1)
            """, (categorie, description, montant, date, fournisseur, ref, immeuble_id))
        
        print(f"\n✓ {len(depenses)} dépenses ajoutées")
        
        # Ajouter du personnel
        personnel = [
            ('Mansouri', 'Hassan', 'Gardien', '+212 6 11 22 33 44', 'hassan.mansouri@tb4.ma', 'Fatima Mansouri +212 6 99 88 77 66', '2020-01-01', 3500),
            ('Tazi', 'Rachid', 'Agent de Sécurité', '+212 6 22 33 44 55', 'rachid.tazi@tb4.ma', 'Amina Tazi +212 6 88 77 66 55', '2020-06-15', 3200),
            ('Berrada', 'Fatima', 'Agent d\'Entretien', '+212 6 33 44 55 66', 'fatima.berrada@tb4.ma', 'Mohammed Berrada +212 6 77 66 55 44', '2021-03-01', 2800),
            ('Alaoui', 'Ahmed', 'Jardinier', '+212 6 44 55 66 77', 'ahmed.alaoui@tb4.ma', 'Khadija Alaoui +212 6 66 55 44 33', '2021-09-01', 2500),
        ]
        
        for nom, prenom, fonction, tel, email, contact, date_emb, salaire in personnel:
            cursor.execute("""
                INSERT INTO personnel (nom, prenom, fonction, telephone, email, 
                                     contact_urgence, date_embauche, salaire)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (nom, prenom, fonction, tel, email, contact, date_emb, salaire))
        
        print(f"✓ {len(personnel)} employés ajoutés")
        
        # Ajouter des annonces
        annonces = [
            ('Travaux de rénovation', 'Des travaux de rénovation des halls d\'entrée sont prévus du 15 au 30 janvier. Merci de votre compréhension.', 
             'info', '2024-01-10', '2024-01-30', None),
            ('Coupure d\'eau programmée', 'Une coupure d\'eau est prévue le 20 janvier de 9h à 12h pour maintenance du réseau.', 
             'urgent', '2024-01-18', '2024-01-20', None),
            ('Nouveau service de gardiennage', 'Un nouveau service de gardiennage 24h/24 est maintenant disponible. Contactez l\'administration pour plus d\'informations.', 
             'service', '2024-01-01', None, None),
            ('Assemblée générale', 'L\'assemblée générale annuelle se tiendra le 15 février 2024 à 18h dans la salle commune.', 
             'urgent', '2024-02-01', '2024-02-15', None),
        ]
        
        for titre, contenu, type_ann, date_debut, date_fin, immeuble_id in annonces:
            cursor.execute("""
                INSERT INTO annonces (titre, contenu, type, date_debut, date_fin, 
                                    immeuble_id, created_by)
                VALUES (?, ?, ?, ?, ?, ?, 1)
            """, (titre, contenu, type_ann, date_debut, date_fin, immeuble_id))
        
        print(f"✓ {len(annonces)} annonces ajoutées")
        
        conn.commit()
        print("\n✅ Données de démonstration ajoutées avec succès!")
        print("\n📋 Comptes de test créés:")
        print("   Admin: admin / admin123")
        print("   Propriétaires: GH1_01, GH1_02, GH2_01, etc. / demo123")
        
    except Exception as e:
        conn.rollback()
        print(f"\n❌ Erreur: {e}")
    finally:
        conn.close()

if __name__ == '__main__':
    add_demo_data()