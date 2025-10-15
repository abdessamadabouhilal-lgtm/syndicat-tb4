from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, send_file
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from datetime import datetime, timedelta
import os
import json

from database.db_manager import DatabaseManager

app = Flask(__name__)
app.secret_key = 'votre_cle_secrete_tres_securisee_tb4_2024'
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=2)

# Configuration Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Veuillez vous connecter pour accéder à cette page.'

# Initialiser le gestionnaire de base de données
db = DatabaseManager()

class User(UserMixin):
    def __init__(self, id, username, role, nom, prenom, email, permissions=None):
        self.id = id
        self.username = username
        self.role = role
        self.nom = nom
        self.prenom = prenom
        self.email = email
        self.permissions = permissions or {}

@login_manager.user_loader
def load_user(user_id):
    result = db.execute_query("SELECT * FROM utilisateurs WHERE id = ?", (user_id,))
    if result:
        user = result[0]
        permissions = {}
        if user['role'] == 'gestionnaire':
            perms = db.execute_query("SELECT * FROM permissions WHERE utilisateur_id = ?", (user_id,))
            if perms:
                permissions = {
                    'immeubles': perms[0].get('immeubles', 0),
                    'proprietaires': perms[0].get('proprietaires', 0),
                    'finances': perms[0].get('finances', 0),
                    'personnel': perms[0].get('personnel', 0),
                    'annonces': perms[0].get('annonces', 0),
                    'utilisateurs': perms[0].get('utilisateurs', 0)
                }
        return User(user['id'], user['username'], user['role'], 
                   user['nom'], user['prenom'], user['email'], permissions)
    return None

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role not in ['admin', 'gestionnaire']:
            flash('Accès réservé aux administrateurs et gestionnaires.', 'danger')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def permission_required(permission_name):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                return redirect(url_for('login'))
            
            # Admin a tous les droits
            if current_user.role == 'admin':
                return f(*args, **kwargs)
            
            # Gestionnaire doit avoir la permission
            if current_user.role == 'gestionnaire':
                if current_user.permissions.get(permission_name):
                    return f(*args, **kwargs)
                else:
                    flash(f'Vous n\'avez pas accès à cette section.', 'danger')
                    return redirect(url_for('admin_dashboard'))
            
            # Autres rôles n'ont pas accès
            flash('Accès non autorisé.', 'danger')
            return redirect(url_for('index'))
        return decorated_function
    return decorator

# Routes d'authentification
@app.route('/')
def index():
    if current_user.is_authenticated:
        if current_user.role == 'admin':
            return redirect(url_for('admin_dashboard'))
        else:
            return redirect(url_for('proprietaire_dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        result = db.execute_query("SELECT * FROM utilisateurs WHERE username = ? AND actif = 1", (username,))
        
        if result and check_password_hash(result[0]['password_hash'], password):
            user_data = result[0]
            user = User(user_data['id'], user_data['username'], user_data['role'],
                       user_data['nom'], user_data['prenom'], user_data['email'])
            login_user(user, remember=True)
            
            # Mettre à jour la date de dernière connexion
            db.execute_update("UPDATE utilisateurs SET last_login = ? WHERE id = ?",
                            (datetime.now(), user_data['id']))
            
            flash(f'Bienvenue {user_data["prenom"]} {user_data["nom"]}!', 'success')
            
            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
            
            if user.role == 'admin':
                return redirect(url_for('admin_dashboard'))
            else:
                return redirect(url_for('proprietaire_dashboard'))
        else:
            flash('Identifiants incorrects ou compte désactivé.', 'danger')
    
    return render_template('auth/login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Vous avez été déconnecté avec succès.', 'info')
    return redirect(url_for('login'))

# Routes Admin
@app.route('/admin/dashboard')
@login_required
@admin_required
def admin_dashboard():
    annee_courante = datetime.now().year
    
    # Statistiques générales
    immeubles = db.get_immeubles()
    proprietaires = db.get_all_proprietaires()
    stats_financieres = db.get_statistiques_financieres(annee_courante)
    proprietaires_retard = db.get_proprietaires_en_retard(annee_courante)
    
    # Annonces actives
    annonces = db.execute_query("""
        SELECT a.*, i.code as immeuble_code
        FROM annonces a
        LEFT JOIN immeubles i ON a.immeuble_id = i.id
        WHERE a.actif = 1 AND (a.date_fin IS NULL OR a.date_fin >= date('now'))
        ORDER BY a.created_at DESC
        LIMIT 5
    """)
    
    return render_template('admin/dashboard.html',
                         immeubles=immeubles,
                         total_proprietaires=len(proprietaires),
                         stats=stats_financieres,
                         proprietaires_retard=len(proprietaires_retard),
                         annonces=annonces,
                         annee=annee_courante)

@app.route('/admin/immeubles')
@login_required
@permission_required('immeubles')
def admin_immeubles():
    immeubles = db.get_immeubles()
    immeubles_data = []
    
    for immeuble in immeubles:
        appartements = db.get_appartements_by_immeuble(immeuble['id'])
        occupes = sum(1 for apt in appartements if db.get_proprietaire_by_appartement(apt['id']))
        immeubles_data.append({
            'immeuble': immeuble,
            'total_appartements': len(appartements),
            'appartements_occupes': occupes,
            'appartements_libres': len(appartements) - occupes
        })
    
    return render_template('admin/immeubles.html', immeubles=immeubles_data)

@app.route('/admin/immeuble/<int:immeuble_id>')
@login_required
@admin_required
def admin_immeuble_detail(immeuble_id):
    immeuble = db.execute_query("SELECT * FROM immeubles WHERE id = ?", (immeuble_id,))[0]
    appartements = db.get_appartements_by_immeuble(immeuble_id)
    
    appartements_data = []
    for apt in appartements:
        proprietaire = db.get_proprietaire_by_appartement(apt['id'])
        appartements_data.append({
            'appartement': apt,
            'proprietaire': proprietaire
        })
    
    return render_template('admin/immeuble_detail.html', 
                         immeuble=immeuble, 
                         appartements=appartements_data)

@app.route('/admin/proprietaires')
@login_required
@permission_required('proprietaires')
def admin_proprietaires():
    proprietaires = db.get_all_proprietaires()
    return render_template('admin/proprietaires.html', proprietaires=proprietaires)

@app.route('/admin/proprietaire/add', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_add_proprietaire():
    if request.method == 'POST':
        try:
            # Récupérer les données du formulaire
            immeuble_id = request.form.get('immeuble_id')
            appartement_numero = request.form.get('appartement_numero')
            nom = request.form.get('nom')
            prenom = request.form.get('prenom')
            date_acquisition = request.form.get('date_acquisition')
            telephone = request.form.get('telephone')
            email = request.form.get('email')
            contact_urgence = request.form.get('contact_urgence')
            creer_compte = request.form.get('creer_compte') == 'on'
            
            # Trouver l'appartement
            appartement = db.execute_query("""
                SELECT * FROM appartements 
                WHERE immeuble_id = ? AND numero = ?
            """, (immeuble_id, appartement_numero))
            
            if not appartement:
                flash('Appartement non trouvé.', 'danger')
                return redirect(url_for('admin_add_proprietaire'))
            
            appartement_id = appartement[0]['id']
            
            # Vérifier si l'appartement a déjà un propriétaire
            existing = db.get_proprietaire_by_appartement(appartement_id)
            if existing:
                flash('Cet appartement a déjà un propriétaire.', 'danger')
                return redirect(url_for('admin_add_proprietaire'))
            
            utilisateur_id = None
            
            # Créer un compte utilisateur si demandé
            if creer_compte:
                username = f"{immeuble_id}_{appartement_numero}"
                password = request.form.get('password', 'proprietaire123')
                password_hash = generate_password_hash(password)
                
                utilisateur_id = db.execute_update("""
                    INSERT INTO utilisateurs (username, password_hash, role, nom, prenom, email, telephone, contact_urgence)
                    VALUES (?, ?, 'proprietaire', ?, ?, ?, ?, ?)
                """, (username, password_hash, nom, prenom, email, telephone, contact_urgence))
            
            # Créer le propriétaire
            db.execute_update("""
                INSERT INTO proprietaires (utilisateur_id, appartement_id, nom, prenom, 
                                         date_acquisition, telephone, email, contact_urgence)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (utilisateur_id, appartement_id, nom, prenom, date_acquisition, 
                  telephone, email, contact_urgence))
            
            flash('Propriétaire ajouté avec succès!', 'success')
            return redirect(url_for('admin_proprietaires'))
            
        except Exception as e:
            flash(f'Erreur lors de l\'ajout: {str(e)}', 'danger')
    
    immeubles = db.get_immeubles()
    return render_template('admin/add_proprietaire.html', immeubles=immeubles)

@app.route('/admin/proprietaire/<int:proprietaire_id>')
@login_required
@admin_required
def admin_proprietaire_detail(proprietaire_id):
    proprietaire = db.execute_query("""
        SELECT p.*, u.username, u.actif,
               a.numero as appart_numero, a.id as appartement_id,
               i.code as immeuble_code, i.nom as immeuble_nom
        FROM proprietaires p
        LEFT JOIN utilisateurs u ON p.utilisateur_id = u.id
        JOIN appartements a ON p.appartement_id = a.id
        JOIN immeubles i ON a.immeuble_id = i.id
        WHERE p.id = ?
    """, (proprietaire_id,))
    
    if not proprietaire:
        flash('Propriétaire non trouvé.', 'danger')
        return redirect(url_for('admin_proprietaires'))
    
    proprietaire = proprietaire[0]
    
    # Récupérer l'historique des paiements
    paiements = db.get_paiements_by_proprietaire(proprietaire_id)
    
    # Calculer les statistiques de paiement
    annee_courante = datetime.now().year
    paiements_annee = [p for p in paiements if p['annee'] == annee_courante]
    total_paye = sum(p['montant'] for p in paiements_annee)
    mois_payes = len(set(p['mois'] for p in paiements_annee if p['mois']))
    
    return render_template('admin/proprietaire_detail.html',
                         proprietaire=proprietaire,
                         paiements=paiements,
                         total_paye=total_paye,
                         mois_payes=mois_payes,
                         annee=annee_courante)

@app.route('/admin/finances')
@login_required
@permission_required('finances')
def admin_finances():
    annee = request.args.get('annee', datetime.now().year, type=int)
    
    stats = db.get_statistiques_financieres(annee)
    
    # Paiements récents
    paiements_recents = db.execute_query("""
        SELECT p.*, pr.nom, pr.prenom, a.numero as appart_numero, i.code as immeuble_code
        FROM paiements p
        JOIN proprietaires pr ON p.proprietaire_id = pr.id
        JOIN appartements a ON p.appartement_id = a.id
        JOIN immeubles i ON a.immeuble_id = i.id
        WHERE p.annee = ?
        ORDER BY p.date_paiement DESC
        LIMIT 20
    """, (annee,))
    
    # Dépenses récentes
    depenses_recentes = db.execute_query("""
        SELECT d.*, i.code as immeuble_code
        FROM depenses d
        LEFT JOIN immeubles i ON d.immeuble_id = i.id
        WHERE strftime('%Y', d.date_depense) = ?
        ORDER BY d.date_depense DESC
        LIMIT 20
    """, (str(annee),))
    
    return render_template('admin/finances.html',
                         stats=stats,
                         paiements=paiements_recents,
                         depenses=depenses_recentes,
                         annee=annee)

@app.route('/admin/paiement/delete/<int:paiement_id>', methods=['POST'])
@login_required
@admin_required
def admin_delete_paiement(paiement_id):
    try:
        db.execute_update("DELETE FROM paiements WHERE id = ?", (paiement_id,))
        flash('Paiement supprimé avec succès!', 'success')
    except Exception as e:
        flash(f'Erreur lors de la suppression: {str(e)}', 'danger')
    return redirect(request.referrer or url_for('admin_finances'))

@app.route('/admin/proprietaire/delete/<int:proprietaire_id>', methods=['POST'])
@login_required
@admin_required
def admin_delete_proprietaire(proprietaire_id):
    try:
        # Supprimer d'abord les paiements associés
        db.execute_update("DELETE FROM paiements WHERE proprietaire_id = ?", (proprietaire_id,))
        
        # Récupérer l'utilisateur associé
        prop = db.execute_query("SELECT utilisateur_id FROM proprietaires WHERE id = ?", (proprietaire_id,))
        if prop and prop[0]['utilisateur_id']:
            db.execute_update("DELETE FROM utilisateurs WHERE id = ?", (prop[0]['utilisateur_id'],))
        
        # Supprimer le propriétaire
        db.execute_update("DELETE FROM proprietaires WHERE id = ?", (proprietaire_id,))
        flash('Propriétaire supprimé avec succès!', 'success')
    except Exception as e:
        flash(f'Erreur lors de la suppression: {str(e)}', 'danger')
    return redirect(url_for('admin_proprietaires'))

@app.route('/admin/depense/delete/<int:depense_id>', methods=['POST'])
@login_required
@admin_required
def admin_delete_depense(depense_id):
    try:
        db.execute_update("DELETE FROM depenses WHERE id = ?", (depense_id,))
        flash('Dépense supprimée avec succès!', 'success')
    except Exception as e:
        flash(f'Erreur lors de la suppression: {str(e)}', 'danger')
    return redirect(request.referrer or url_for('admin_finances'))

@app.route('/admin/personnel/delete/<int:personnel_id>', methods=['POST'])
@login_required
@admin_required
def admin_delete_personnel(personnel_id):
    try:
        db.execute_update("DELETE FROM personnel WHERE id = ?", (personnel_id,))
        flash('Employé supprimé avec succès!', 'success')
    except Exception as e:
        flash(f'Erreur lors de la suppression: {str(e)}', 'danger')
    return redirect(url_for('admin_personnel'))

@app.route('/admin/annonce/delete/<int:annonce_id>', methods=['POST'])
@login_required
@admin_required
def admin_delete_annonce(annonce_id):
    try:
        db.execute_update("DELETE FROM annonces WHERE id = ?", (annonce_id,))
        flash('Annonce supprimée avec succès!', 'success')
    except Exception as e:
        flash(f'Erreur lors de la suppression: {str(e)}', 'danger')
    return redirect(url_for('admin_annonces'))

@app.route('/admin/users')
@login_required
@permission_required('utilisateurs')
def admin_users():
    users = db.execute_query("""
        SELECT u.*, 
               CASE 
                   WHEN p.id IS NOT NULL THEN i.code || ' - Apt ' || a.numero
                   ELSE 'N/A'
               END as appartement_info
        FROM utilisateurs u
        LEFT JOIN proprietaires p ON u.id = p.utilisateur_id
        LEFT JOIN appartements a ON p.appartement_id = a.id
        LEFT JOIN immeubles i ON a.immeuble_id = i.id
        ORDER BY u.role, u.nom, u.prenom
    """)
    return render_template('admin/users.html', users=users)

@app.route('/admin/user/add', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_add_user():
    if request.method == 'POST':
        try:
            username = request.form.get('username')
            password = request.form.get('password')
            role = request.form.get('role')
            nom = request.form.get('nom')
            prenom = request.form.get('prenom')
            email = request.form.get('email')
            telephone = request.form.get('telephone')
            contact_urgence = request.form.get('contact_urgence')
            
            # Vérifier si le username existe déjà
            existing = db.execute_query("SELECT id FROM utilisateurs WHERE username = ?", (username,))
            if existing:
                flash('Ce nom d\'utilisateur existe déjà!', 'danger')
                return redirect(url_for('admin_add_user'))
            
            password_hash = generate_password_hash(password)
            
            user_id = db.execute_update("""
                INSERT INTO utilisateurs (username, password_hash, role, nom, prenom, 
                                        email, telephone, contact_urgence)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (username, password_hash, role, nom, prenom, email, telephone, contact_urgence))
            
            # Si c'est un gestionnaire, enregistrer les permissions
            if role == 'gestionnaire':
                immeubles = 1 if request.form.get('perm_immeubles') else 0
                proprietaires = 1 if request.form.get('perm_proprietaires') else 0
                finances = 1 if request.form.get('perm_finances') else 0
                personnel = 1 if request.form.get('perm_personnel') else 0
                annonces = 1 if request.form.get('perm_annonces') else 0
                utilisateurs = 1 if request.form.get('perm_utilisateurs') else 0
                
                db.execute_update("""
                    INSERT INTO permissions (utilisateur_id, immeubles, proprietaires, finances, 
                                           personnel, annonces, utilisateurs)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (user_id, immeubles, proprietaires, finances, personnel, annonces, utilisateurs))
            
            flash('Utilisateur créé avec succès!', 'success')
            return redirect(url_for('admin_users'))
            
        except Exception as e:
            flash(f'Erreur lors de la création: {str(e)}', 'danger')
    
    return render_template('admin/add_user.html')

@app.route('/admin/user/edit/<int:user_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_edit_user(user_id):
    if request.method == 'POST':
        try:
            nom = request.form.get('nom')
            prenom = request.form.get('prenom')
            email = request.form.get('email')
            telephone = request.form.get('telephone')
            contact_urgence = request.form.get('contact_urgence')
            actif = 1 if request.form.get('actif') == 'on' else 0
            
            # Changer le mot de passe si fourni
            new_password = request.form.get('new_password')
            if new_password:
                password_hash = generate_password_hash(new_password)
                db.execute_update("""
                    UPDATE utilisateurs 
                    SET nom = ?, prenom = ?, email = ?, telephone = ?, 
                        contact_urgence = ?, actif = ?, password_hash = ?
                    WHERE id = ?
                """, (nom, prenom, email, telephone, contact_urgence, actif, password_hash, user_id))
            else:
                db.execute_update("""
                    UPDATE utilisateurs 
                    SET nom = ?, prenom = ?, email = ?, telephone = ?, 
                        contact_urgence = ?, actif = ?
                    WHERE id = ?
                """, (nom, prenom, email, telephone, contact_urgence, actif, user_id))
            
            flash('Utilisateur modifié avec succès!', 'success')
            return redirect(url_for('admin_users'))
            
        except Exception as e:
            flash(f'Erreur lors de la modification: {str(e)}', 'danger')
    
    user = db.execute_query("SELECT * FROM utilisateurs WHERE id = ?", (user_id,))
    if not user:
        flash('Utilisateur non trouvé.', 'danger')
        return redirect(url_for('admin_users'))
    
    return render_template('admin/edit_user.html', user=user[0])

@app.route('/admin/user/delete/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def admin_delete_user(user_id):
    try:
        # Ne pas permettre la suppression de l'admin principal
        if user_id == 1:
            flash('Impossible de supprimer le compte administrateur principal!', 'danger')
            return redirect(url_for('admin_users'))
        
        # Vérifier si l'utilisateur est un propriétaire
        prop = db.execute_query("SELECT id FROM proprietaires WHERE utilisateur_id = ?", (user_id,))
        if prop:
            flash('Impossible de supprimer cet utilisateur car il est associé à un propriétaire. Supprimez d\'abord le propriétaire.', 'danger')
            return redirect(url_for('admin_users'))
        
        db.execute_update("DELETE FROM utilisateurs WHERE id = ?", (user_id,))
        flash('Utilisateur supprimé avec succès!', 'success')
    except Exception as e:
        flash(f'Erreur lors de la suppression: {str(e)}', 'danger')
    return redirect(url_for('admin_users'))

@app.route('/admin/user/toggle/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def admin_toggle_user(user_id):
    try:
        user = db.execute_query("SELECT actif FROM utilisateurs WHERE id = ?", (user_id,))
        if user:
            new_status = 0 if user[0]['actif'] else 1
            db.execute_update("UPDATE utilisateurs SET actif = ? WHERE id = ?", (new_status, user_id))
            status_text = 'activé' if new_status else 'désactivé'
            flash(f'Utilisateur {status_text} avec succès!', 'success')
    except Exception as e:
        flash(f'Erreur: {str(e)}', 'danger')
    return redirect(url_for('admin_users'))

@app.route('/admin/paiement/add', methods=['POST'])
@login_required
@admin_required
def admin_add_paiement():
    try:
        proprietaire_id = request.form.get('proprietaire_id')
        appartement_id = request.form.get('appartement_id')
        montant = float(request.form.get('montant'))
        type_paiement = request.form.get('type')
        mois = request.form.get('mois', type=int) if request.form.get('mois') else None
        annee = request.form.get('annee', type=int)
        date_paiement = request.form.get('date_paiement')
        mode_paiement = request.form.get('mode_paiement')
        reference = request.form.get('reference')
        notes = request.form.get('notes')
        
        db.execute_update("""
            INSERT INTO paiements (proprietaire_id, appartement_id, montant, type, mois, annee,
                                 date_paiement, mode_paiement, reference, notes, created_by)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (proprietaire_id, appartement_id, montant, type_paiement, mois, annee,
              date_paiement, mode_paiement, reference, notes, current_user.id))
        
        flash('Paiement enregistré avec succès!', 'success')
    except Exception as e:
        flash(f'Erreur lors de l\'enregistrement: {str(e)}', 'danger')
    
    return redirect(request.referrer or url_for('admin_finances'))

@app.route('/admin/depense/add', methods=['POST'])
@login_required
@admin_required
def admin_add_depense():
    try:
        categorie = request.form.get('categorie')
        description = request.form.get('description')
        montant = float(request.form.get('montant'))
        date_depense = request.form.get('date_depense')
        fournisseur = request.form.get('fournisseur')
        reference = request.form.get('reference')
        immeuble_id = request.form.get('immeuble_id') if request.form.get('immeuble_id') else None
        notes = request.form.get('notes')
        
        db.execute_update("""
            INSERT INTO depenses (categorie, description, montant, date_depense,
                                fournisseur, reference, immeuble_id, notes, created_by)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (categorie, description, montant, date_depense, fournisseur,
              reference, immeuble_id, notes, current_user.id))
        
        flash('Dépense enregistrée avec succès!', 'success')
    except Exception as e:
        flash(f'Erreur lors de l\'enregistrement: {str(e)}', 'danger')
    
    return redirect(request.referrer or url_for('admin_finances'))

@app.route('/admin/personnel')
@login_required
@permission_required('personnel')
def admin_personnel():
    personnel = db.execute_query("SELECT * FROM personnel ORDER BY nom, prenom")
    return render_template('admin/personnel.html', personnel=personnel)

@app.route('/admin/personnel/add', methods=['POST'])
@login_required
@admin_required
def admin_add_personnel():
    try:
        nom = request.form.get('nom')
        prenom = request.form.get('prenom')
        fonction = request.form.get('fonction')
        telephone = request.form.get('telephone')
        email = request.form.get('email')
        contact_urgence = request.form.get('contact_urgence')
        date_embauche = request.form.get('date_embauche')
        salaire = float(request.form.get('salaire', 0))
        notes = request.form.get('notes')
        
        db.execute_update("""
            INSERT INTO personnel (nom, prenom, fonction, telephone, email,
                                 contact_urgence, date_embauche, salaire, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (nom, prenom, fonction, telephone, email, contact_urgence,
              date_embauche, salaire, notes))
        
        flash('Personnel ajouté avec succès!', 'success')
    except Exception as e:
        flash(f'Erreur lors de l\'ajout: {str(e)}', 'danger')
    
    return redirect(url_for('admin_personnel'))

@app.route('/admin/annonces')
@login_required
@permission_required('annonces')
def admin_annonces():
    annonces = db.execute_query("""
        SELECT a.*, i.code as immeuble_code, u.nom as created_by_nom
        FROM annonces a
        LEFT JOIN immeubles i ON a.immeuble_id = i.id
        LEFT JOIN utilisateurs u ON a.created_by = u.id
        ORDER BY a.created_at DESC
    """)
    return render_template('admin/annonces.html', annonces=annonces)

@app.route('/admin/annonce/add', methods=['POST'])
@login_required
@admin_required
def admin_add_annonce():
    try:
        titre = request.form.get('titre')
        contenu = request.form.get('contenu')
        type_annonce = request.form.get('type')
        date_debut = request.form.get('date_debut')
        date_fin = request.form.get('date_fin') if request.form.get('date_fin') else None
        immeuble_id = request.form.get('immeuble_id') if request.form.get('immeuble_id') else None
        
        db.execute_update("""
            INSERT INTO annonces (titre, contenu, type, date_debut, date_fin,
                                immeuble_id, created_by)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (titre, contenu, type_annonce, date_debut, date_fin,
              immeuble_id, current_user.id))
        
        flash('Annonce créée avec succès!', 'success')
    except Exception as e:
        flash(f'Erreur lors de la création: {str(e)}', 'danger')
    
    return redirect(url_for('admin_annonces'))

# Routes Propriétaire
@app.route('/proprietaire/dashboard')
@login_required
def proprietaire_dashboard():
    if current_user.role == 'admin':
        return redirect(url_for('admin_dashboard'))
    
    # Récupérer les informations du propriétaire
    proprietaire = db.execute_query("""
        SELECT p.*, a.numero as appart_numero, a.id as appartement_id,
               i.code as immeuble_code, i.nom as immeuble_nom
        FROM proprietaires p
        JOIN appartements a ON p.appartement_id = a.id
        JOIN immeubles i ON a.immeuble_id = i.id
        WHERE p.utilisateur_id = ?
    """, (current_user.id,))
    
    if not proprietaire:
        flash('Aucune information de propriétaire trouvée.', 'warning')
        return render_template('proprietaire/dashboard.html')
    
    proprietaire = proprietaire[0]
    
    # Statistiques de paiement
    annee_courante = datetime.now().year
    paiements = db.get_paiements_by_proprietaire(proprietaire['id'], annee_courante)
    total_paye = sum(p['montant'] for p in paiements)
    mois_payes = len(set(p['mois'] for p in paiements if p['mois']))
    
    # Annonces actives
    annonces = db.execute_query("""
        SELECT * FROM annonces
        WHERE actif = 1 
        AND (date_fin IS NULL OR date_fin >= date('now'))
        AND (immeuble_id IS NULL OR immeuble_id = ?)
        ORDER BY type DESC, created_at DESC
        LIMIT 5
    """, (proprietaire['appartement_id'],))
    
    return render_template('proprietaire/dashboard.html',
                         proprietaire=proprietaire,
                         paiements=paiements,
                         total_paye=total_paye,
                         mois_payes=mois_payes,
                         annee=annee_courante,
                         annonces=annonces)

@app.route('/proprietaire/paiements')
@login_required
def proprietaire_paiements():
    if current_user.role == 'admin':
        return redirect(url_for('admin_dashboard'))
    
    proprietaire = db.execute_query("""
        SELECT p.* FROM proprietaires p WHERE p.utilisateur_id = ?
    """, (current_user.id,))
    
    if not proprietaire:
        flash('Aucune information de propriétaire trouvée.', 'warning')
        return redirect(url_for('proprietaire_dashboard'))
    
    annee = request.args.get('annee', datetime.now().year, type=int)
    paiements = db.get_paiements_by_proprietaire(proprietaire[0]['id'], annee)
    
    return render_template('proprietaire/paiements.html',
                         paiements=paiements,
                         annee=annee)

# API Routes
@app.route('/api/appartements/<int:immeuble_id>')
@login_required
def api_get_appartements(immeuble_id):
    appartements = db.get_appartements_by_immeuble(immeuble_id)
    return jsonify([dict(apt) for apt in appartements])

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)