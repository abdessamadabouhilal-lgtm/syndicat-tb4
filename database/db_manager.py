import sqlite3
import os
from datetime import datetime
from werkzeug.security import generate_password_hash

class DatabaseManager:
    def __init__(self, db_path='syndicat.db'):
        self.db_path = db_path
        self.init_database()
    
    def get_connection(self):
        """Crée une connexion à la base de données"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_database(self):
        """Initialise la base de données avec le schéma"""
        if not os.path.exists(self.db_path):
            conn = self.get_connection()
            with open('database/schema.sql', 'r', encoding='utf-8') as f:
                conn.executescript(f.read())
            conn.commit()
            conn.close()
            self.populate_initial_data()
    
    def populate_initial_data(self):
        """Remplit la base avec les données initiales"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            # Créer l'utilisateur admin par défaut
            admin_password = generate_password_hash('admin123')
            cursor.execute("""
                INSERT INTO utilisateurs (username, password_hash, role, nom, prenom, email)
                VALUES (?, ?, ?, ?, ?, ?)
            """, ('admin', admin_password, 'admin', 'Administrateur', 'Système', 'admin@tb4.ma'))
            
            # Créer les 5 immeubles
            immeubles_data = [
                ('GH1', 'Immeuble GH1', 41),
                ('GH2', 'Immeuble GH2', 41),
                ('GH3', 'Immeuble GH3', 41),
                ('GH4', 'Immeuble GH4', 53),
                ('GH5', 'Immeuble GH5', 53)
            ]
            
            for code, nom, nb_apparts in immeubles_data:
                cursor.execute("""
                    INSERT INTO immeubles (code, nom, nombre_appartements)
                    VALUES (?, ?, ?)
                """, (code, nom, nb_apparts))
                
                immeuble_id = cursor.lastrowid
                
                # Créer les appartements pour chaque immeuble
                for i in range(1, nb_apparts + 1):
                    numero = f"{i:02d}"
                    etage = (i - 1) // 4 + 1  # Approximation: 4 appartements par étage
                    cursor.execute("""
                        INSERT INTO appartements (immeuble_id, numero, etage)
                        VALUES (?, ?, ?)
                    """, (immeuble_id, numero, etage))
            
            conn.commit()
            print("Base de données initialisée avec succès!")
            
        except Exception as e:
            conn.rollback()
            print(f"Erreur lors de l'initialisation: {e}")
        finally:
            conn.close()
    
    def execute_query(self, query, params=None):
        """Exécute une requête SELECT et retourne les résultats"""
        conn = self.get_connection()
        cursor = conn.cursor()
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        results = cursor.fetchall()
        conn.close()
        return results
    
    def execute_update(self, query, params=None):
        """Exécute une requête INSERT/UPDATE/DELETE"""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            conn.commit()
            return cursor.lastrowid
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()
    
    def get_immeubles(self):
        """Récupère tous les immeubles"""
        return self.execute_query("SELECT * FROM immeubles ORDER BY code")
    
    def get_appartements_by_immeuble(self, immeuble_id):
        """Récupère tous les appartements d'un immeuble"""
        return self.execute_query("""
            SELECT a.*, i.code as immeuble_code, i.nom as immeuble_nom
            FROM appartements a
            JOIN immeubles i ON a.immeuble_id = i.id
            WHERE a.immeuble_id = ?
            ORDER BY CAST(a.numero AS INTEGER)
        """, (immeuble_id,))
    
    def get_proprietaire_by_appartement(self, appartement_id):
        """Récupère le propriétaire d'un appartement"""
        results = self.execute_query("""
            SELECT p.*, u.username, u.email as user_email, u.actif,
                   a.numero as appart_numero, i.code as immeuble_code
            FROM proprietaires p
            LEFT JOIN utilisateurs u ON p.utilisateur_id = u.id
            JOIN appartements a ON p.appartement_id = a.id
            JOIN immeubles i ON a.immeuble_id = i.id
            WHERE p.appartement_id = ?
        """, (appartement_id,))
        return results[0] if results else None
    
    def get_all_proprietaires(self):
        """Récupère tous les propriétaires"""
        return self.execute_query("""
            SELECT p.*, u.username, u.actif,
                   a.numero as appart_numero, i.code as immeuble_code, i.nom as immeuble_nom
            FROM proprietaires p
            LEFT JOIN utilisateurs u ON p.utilisateur_id = u.id
            JOIN appartements a ON p.appartement_id = a.id
            JOIN immeubles i ON a.immeuble_id = i.id
            ORDER BY i.code, CAST(a.numero AS INTEGER)
        """)
    
    def get_paiements_by_proprietaire(self, proprietaire_id, annee=None):
        """Récupère les paiements d'un propriétaire"""
        if annee:
            return self.execute_query("""
                SELECT * FROM paiements
                WHERE proprietaire_id = ? AND annee = ?
                ORDER BY annee DESC, mois DESC
            """, (proprietaire_id, annee))
        else:
            return self.execute_query("""
                SELECT * FROM paiements
                WHERE proprietaire_id = ?
                ORDER BY annee DESC, mois DESC
            """, (proprietaire_id,))
    
    def get_statistiques_financieres(self, annee=None):
        """Récupère les statistiques financières"""
        if annee:
            paiements = self.execute_query("""
                SELECT SUM(montant) as total FROM paiements WHERE annee = ?
            """, (annee,))
            depenses = self.execute_query("""
                SELECT SUM(montant) as total FROM depenses 
                WHERE strftime('%Y', date_depense) = ?
            """, (str(annee),))
        else:
            paiements = self.execute_query("SELECT SUM(montant) as total FROM paiements")
            depenses = self.execute_query("SELECT SUM(montant) as total FROM depenses")
        
        total_paiements = paiements[0]['total'] if paiements[0]['total'] else 0
        total_depenses = depenses[0]['total'] if depenses[0]['total'] else 0
        
        return {
            'total_paiements': total_paiements,
            'total_depenses': total_depenses,
            'solde': total_paiements - total_depenses
        }
    
    def get_proprietaires_en_retard(self, annee):
        """Récupère les propriétaires en retard de paiement"""
        return self.execute_query("""
            SELECT p.*, a.numero as appart_numero, i.code as immeuble_code,
                   COUNT(DISTINCT pmt.mois) as mois_payes
            FROM proprietaires p
            JOIN appartements a ON p.appartement_id = a.id
            JOIN immeubles i ON a.immeuble_id = i.id
            LEFT JOIN paiements pmt ON p.id = pmt.proprietaire_id AND pmt.annee = ?
            GROUP BY p.id
            HAVING mois_payes < 12
            ORDER BY i.code, CAST(a.numero AS INTEGER)
        """, (annee,))