
from datetime import datetime
from model import (
    get_types,supprimer_equipement_model,
    get_marques_by_type,get_equipement_by_id,
    get_localisation_suggestions,get_photos_by_type,
    ajouter_equipement_db,DB_PATH,modifier_equipement,serie_existe
)
import model


# =============================
# TYPE → MARQUES
# =============================
def on_type_selected(event, comboType, comboMarque):
    type_nom = comboType.get()
    marques = get_marques_by_type(type_nom)
    comboMarque["values"] = marques
    comboMarque.set("")


# =============================
# AUTOCOMPLETE LOCALISATION
# =============================
def on_localisation_keyrelease(event, entry_var, listbox, entry, root):
    value = entry_var.get()

    if not value:
        listbox.place_forget()
        return

    suggestions = get_localisation_suggestions(value)
    listbox.delete(0, "end")

    for s in suggestions[:6]:
        listbox.insert("end", s)

    if suggestions:
        # 🔥 POSITION ABSOLUE (solution définitive)
        x = entry.winfo_rootx() - root.winfo_rootx()
        y = entry.winfo_rooty() - root.winfo_rooty() + entry.winfo_height()

        listbox.place(
            x=x,
            y=y,
            width=entry.winfo_width()
        )
    else:
        listbox.place_forget()


def on_localisation_select(event, entry_var, listbox):
    if not listbox.curselection():
        return

    value = listbox.get(listbox.curselection())
    entry_var.set(value)
    listbox.place_forget()


# =============================
# NAVIGATION CLAVIER ↑ ↓
# =============================

def localisation_focus_listbox(listbox):
    if listbox.size() > 0:
        listbox.focus_set()
        listbox.selection_clear(0, "end")
        listbox.selection_set(0)
        listbox.activate(0)


def localisation_move_down(listbox):
    if listbox.size() == 0:
        return

    index = listbox.curselection()
    if not index:
        listbox.selection_set(0)
        listbox.activate(0)
        return

    i = index[0]
    if i < listbox.size() - 1:
        listbox.selection_clear(i)
        listbox.selection_set(i + 1)
        listbox.activate(i + 1)


def localisation_move_up(listbox):
    index = listbox.curselection()
    if not index:
        return

    i = index[0]
    if i > 0:
        listbox.selection_clear(i)
        listbox.selection_set(i - 1)
        listbox.activate(i - 1)
# =============================
# AJOUT ÉQUIPEMENT
# =============================


def ajouter_equipement(data):

    champs_obligatoires = [
        ("Nom", "Nom"),
        ("Serie", "Série"),
        ("Type", "Type"),
        ("Date", "Date d'achat"),
        ("Marque", "Marque"),
        ("Localisation", "Localisation"),
        ("Modele", "Modèle"),
        ("Statut", "Statut")
    ]

    PLACEHOLDERS = {
        "Nom": "entrer",
        "Serie": "entrer",
        "Localisation": "entrer",
        "Modele": "entrer",
        "Type": "définir",
        "Marque": "définir",
        "Statut": "définir"
    }

    for key, label in champs_obligatoires:
        value = str(data.get(key, "")).strip().lower()

        # ❌ vide réel
        if not value:
            raise ValueError(f"Le champ « {label} » est obligatoire.")

        # ❌ texte placeholder (Entry + Combobox)
        if key in PLACEHOLDERS and value.startswith(PLACEHOLDERS[key]):
            raise ValueError(f"Le champ « {label} » est obligatoire.")
    if serie_existe(data["Serie"]):
        raise ValueError("Ce numéro de série existe déjà.")

    #  date après existence
    try:
        datetime.strptime(data["Date"], "%d/%m/%Y")
    except ValueError:
        raise ValueError("La date d'achat doit être au format JJ/MM/AAAA.")

    ajouter_equipement_db(data)



def get_total_equipment_c():
    return model.get_total_equipements()



# -----------------------------
# Récupérer les équipements (liste de dictionnaires)
# -----------------------------
def recuperer_equipements():
    return model.recuperer_equipements()

def get_types_c():
    return model.get_types()

def get_status_c():
    return model.get_statuts()



# -----------------------------
def calculer_nombre_par_statut():
    resultats = model.requete_nombre_par_statut()

    statuts = {
        "operationnel": 0,
        "prete": 0,
        "en panne": 0,
        "hors service":0
    }

    for statut, nombre in resultats:
        statut = statut.lower().strip()

        if statut == "opérationnel":
            statuts["operationnel"] += nombre
        elif statut == "prêté":
            statuts["prete"] += nombre
        elif statut in statuts:
            statuts[statut] += nombre
    return statuts


# -----------------------------
# Derniers équipements (dashboard)
# -----------------------------
def get_derniers_equipements(n=7):
    return model.derniers_equipements(n)



def modifier_equipement_controller(id_equipement, nouvelles_donnees, anciennes_donnees):

    changements = {
        k: v for k, v in nouvelles_donnees.items()
        if str(v).strip() != str(anciennes_donnees.get(k, "")).strip()
    }

    if not changements:
        raise ValueError("Aucune modification détectée")
    if "Serie" in nouvelles_donnees:
        if serie_existe(nouvelles_donnees["Serie"], id_exclu=id_equipement):
            raise ValueError("Ce numéro de série existe déjà.")


    modifier_equipement(id_equipement, changements, DB_PATH)

    
    return True





def supprimer_equipement_controller(id_equipement):
    if not id_equipement:
        raise ValueError("ID équipement invalide")

    supprimer_equipement_model(id_equipement)

def get_equipement_details_controller(id_equipement):
    if not id_equipement:
        raise ValueError("ID équipement invalide")

    equipement = get_equipement_by_id(id_equipement)

    if not equipement:
        raise ValueError("Équipement introuvable")

    return equipement
# controller les photoss

def get_photos_by_type_controller(type_equipement):
    if not type_equipement:
        return []
    return get_photos_by_type(type_equipement)

