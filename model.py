import sqlite3
import pandas as pd

DB_PATH = "gestion_equipement.db"



def get_all_equipements(db_path=DB_PATH):
    """
    Retourne un DataFrame avec les équipements et leurs informations lisibles.
    """
    query = """
    SELECT 
        e.id_equipement,
        e.nom AS Nom,
        t.nom_type AS Type,
        m.nom_marque AS Marque,
        e.modele AS Modele,
        e.numero_serie AS Serie,
        l.nom_salle AS Localisation,
        s.statut AS Statut
    FROM equipement e
    JOIN type_equipement t ON e.id_type = t.id_type
    JOIN marque m ON e.id_marque = m.id_marque
    JOIN localisation l ON e.id_localisation = l.id_localisation
    JOIN statut_equipement s ON e.id_statut = s.id_statut
    """

    try:
        conn = sqlite3.connect(db_path)
        df = pd.read_sql_query(query, conn)
        conn.close()
        return df

    except Exception as e:
        print(f"Erreur lors du chargement de la base : {e}")
        return pd.DataFrame(columns=[
            "id_equipement",
            "Nom", "Type", "Marque",
            "Modele", "Serie",
            "Localisation", "Statut"
        ])
def serie_existe(numero_serie, id_exclu=None):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    if id_exclu is None:
        cursor.execute("""
            SELECT id_equipement
            FROM equipement
            WHERE numero_serie = ?
            LIMIT 1
        """, (numero_serie,))
    else:
        cursor.execute("""
            SELECT id_equipement
            FROM equipement
            WHERE numero_serie = ?
            AND id_equipement != ?
            LIMIT 1
        """, (numero_serie, id_exclu))

    existe = cursor.fetchone() is not None
    conn.close()
    return existe

def ajouter_equipement_db(data):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

   

    cursor.execute(
        "SELECT id_type FROM type_equipement WHERE nom_type = ?",
        (data["Type"],)
    )
    id_type = cursor.fetchone()[0]

    cursor.execute(
        "SELECT id_marque FROM marque WHERE nom_marque = ?",
        (data["Marque"],)
    )
    id_marque = cursor.fetchone()[0]

    cursor.execute(
        "SELECT id_localisation FROM localisation WHERE nom_salle = ?",
        (data["Localisation"],)
    )
    id_localisation = cursor.fetchone()[0]

    cursor.execute(
        "SELECT id_statut FROM statut_equipement WHERE statut = ?",
        (data["Statut"],)
    )
    id_statut = cursor.fetchone()[0]
   
    # =========================
    # INSERT EQUIPEMENT
    # =========================
    cursor.execute("""
        INSERT INTO equipement (
            nom,
            numero_serie,
            modele,
            date_achat,
            id_type,
            id_marque,
            id_localisation,
            id_statut
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data["Nom"],
        data["Serie"],
        data["Modele"],
        data["Date"],
        id_type,
        id_marque,
        id_localisation,
        id_statut
    ))

    conn.commit()
    conn.close()

def modifier_equipement(id_equipement, champs_modifies, db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    mapping_direct = {
        "Nom": "nom",
        "Modele": "modele",
        "Serie": "numero_serie",
        "Date achat": "date_achat"
    }

    set_clauses = []
    values = []

    for champ, valeur in champs_modifies.items():

        if champ == "Type":
            set_clauses.append("""
                id_type = (
                    SELECT id_type FROM type_equipement WHERE nom_type = ?
                )
            """)
            values.append(valeur)

        elif champ == "Marque":
            set_clauses.append("""
                id_marque = (
                    SELECT id_marque FROM marque WHERE nom_marque = ?
                )
            """)
            values.append(valeur)

        elif champ == "Localisation":
            set_clauses.append("""
                id_localisation = (
                    SELECT id_localisation FROM localisation WHERE nom_salle = ?
                )
            """)
            values.append(valeur)

        elif champ == "Statut":
            set_clauses.append("""
                id_statut = (
                    SELECT id_statut FROM statut_equipement WHERE statut = ?
                )
            """)
            values.append(valeur)

        elif champ in mapping_direct:
            set_clauses.append(f"{mapping_direct[champ]} = ?")
            values.append(valeur)

    if not set_clauses:
        conn.close()
        return 0

    query = f"""
        UPDATE equipement
        SET {', '.join(set_clauses)}
        WHERE id_equipement = ?
    """

    values.append(id_equipement)

    cursor.execute(query, values)
    conn.commit()

    rows = cursor.rowcount
    conn.close()

    return rows

def supprimer_equipement_model(id_equipement):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM equipement WHERE id_equipement = ?",
        (id_equipement,)
    )

    conn.commit()
    conn.close()





# TYPES

def get_types():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT nom_type FROM type_equipement ORDER BY nom_type;")
    result = [row[0] for row in cursor.fetchall()]
    conn.close()
    return result
#statuts
def get_statuts():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT statut FROM statut_equipement ORDER BY statut;")
    result = [row[0] for row in cursor.fetchall()]
    conn.close()
    return result



# =============================
# MARQUES PAR TYPE
# =============================
def get_marques_by_type(type_nom):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT m.nom_marque
        FROM marque m
        JOIN type_marque tm ON m.id_marque = tm.id_marque
        JOIN type_equipement t ON t.id_type = tm.id_type
        WHERE t.nom_type = ?
        ORDER BY m.nom_marque;
    """, (type_nom,))
    result = [row[0] for row in cursor.fetchall()]
    conn.close()
    return result


# =============================
# AUTOCOMPLETE LOCALISATION
# =============================
def get_localisation_suggestions(text):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT nom_salle
        FROM localisation
        WHERE nom_salle LIKE ?
        ORDER BY nom_salle
    """, (text + '%',))
    result = [row[0] for row in cursor.fetchall()]
    conn.close()
    return result

# -----------------------------
# Récupérer tous les équipements (liste de dictionnaires)
# -----------------------------
def recuperer_equipements():
    conn = sqlite3.connect(DB_PATH)
    curseur = conn.cursor()

    curseur.execute("""
        SELECT 
            e.id_equipement,
            e.numero_serie,
            e.modele,
            t.nom_type,
            s.statut,
            m.nom_marque,
            l.nom_salle,
            e.date_achat
        FROM equipement e
        JOIN type_equipement t ON e.id_type = t.id_type
        JOIN statut_equipement s ON e.id_statut = s.id_statut
        JOIN marque m ON e.id_marque = m.id_marque
        JOIN localisation l ON e.id_localisation = l.id_localisation
        ORDER BY e.id_equipement
    """)

    result = []
    for row in curseur.fetchall():
        result.append({
            "id": row[0],
            "numero_serie": row[1],
            "modele": row[2],
            "type": row[3],
            "statut": row[4],
            "marque": row[5],
            "localisation": row[6],
            "date_achat": row[7]
        })

    conn.close()
    return result

def get_total_equipements():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM equipement")
    total = cur.fetchone()[0]
    conn.close()
    return total


# -----------------------------
# Nombre d’équipements par statut
# -----------------------------
def requete_nombre_par_statut():
    conn = sqlite3.connect(DB_PATH)
    curseur = conn.cursor()

    curseur.execute("""
        SELECT s.statut, COUNT(*)
        FROM equipement e
        JOIN statut_equipement s ON e.id_statut = s.id_statut
        GROUP BY s.statut
    """)

    resultats = curseur.fetchall()
    conn.close()
    return resultats


# -----------------------------
# Derniers équipements ajoutés
# -----------------------------
def derniers_equipements(n=5):
    conn = sqlite3.connect(DB_PATH)
    curseur = conn.cursor()

    curseur.execute("""
        SELECT 
            e.id_equipement,
            e.numero_serie,
            e.modele,
            t.nom_type,
            s.statut,
            m.nom_marque,
            l.nom_salle
        FROM equipement e
        JOIN type_equipement t ON e.id_type = t.id_type
        JOIN statut_equipement s ON e.id_statut = s.id_statut
        JOIN marque m ON e.id_marque = m.id_marque
        JOIN localisation l ON e.id_localisation = l.id_localisation
        ORDER BY e.id_equipement DESC
        LIMIT ?
    """, (n,))

    result = []
    for row in curseur.fetchall():
        result.append({
            "id": row[0],
            "numero_serie": row[1],
            "modele": row[2],
            "type": row[3],
            "statut": row[4],
            "marque": row[5],
            "localisation": row[6]
        })

    conn.close()
    return result


def get_equipement_by_id(id_equipement):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            e.id_equipement,
            e.nom AS Nom,
            e.modele AS Modele,
            e.numero_serie AS Serie,
            e.date_achat AS Date,
            t.nom_type AS Type,
            m.nom_marque AS Marque,
            l.nom_salle AS Localisation,
            s.statut AS Statut
        FROM equipement e
        JOIN type_equipement t ON e.id_type = t.id_type
        JOIN marque m ON e.id_marque = m.id_marque
        JOIN localisation l ON e.id_localisation = l.id_localisation
        JOIN statut_equipement s ON e.id_statut = s.id_statut
        WHERE e.id_equipement = ?
    """, (id_equipement,))

    row = cursor.fetchone()
    conn.close()

    return dict(row) if row else None
#recuperer les chemin desphoto de la bdd
def get_photos_by_type(type_equipement):

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT chemin_photo
        FROM photos
        WHERE type_equipement = ?
    """, (type_equipement,))

    rows = cursor.fetchall()
    conn.close()

    # retourne une liste de chemins (strings)
    return [row[0] for row in rows]
