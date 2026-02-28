
import tkinter as tk
import webbrowser
import os
from datetime import date
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from tkcalendar import Calendar, DateEntry
from controller import (
    on_type_selected,
    on_localisation_keyrelease,
    on_localisation_select,
    localisation_focus_listbox,
    localisation_move_up,
    localisation_move_down,
    ajouter_equipement,
    supprimer_equipement_controller,
    modifier_equipement_controller,
    calculer_nombre_par_statut,
    get_derniers_equipements,
    get_types_c,
    get_status_c,
    get_total_equipment_c
)
from model import DB_PATH, get_all_equipements







COLORS = {
    "bg_main": "#f5f7fb",
    "bg_sidebar": "#ffffff",
    "card": "#ffffff",
    "text": "#000000",
    "primary": "#0061ff",
    "danger": "#dc2626",      
    "warning": "#ea580c",    
    "success": "#16a34a",     
    "out":"#705702",
    "border": "#e5e7eb"
}



# ---------------- CLASSE UTILITAIRE : ZONE DÉFILANTE ----------------
class ScrollableFrame(tk.Frame):
    def __init__(self, container, bg_color, *args, **kwargs):
        super().__init__(container, *args, **kwargs)
        self.canvas = tk.Canvas(self, bg=bg_color, highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg=bg_color)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

# ---------------- APPLICATION PRINCIPALE ----------------
class ITApp(tk.Tk):
    def __init__(self):
        super().__init__()

        icon = ImageTk.PhotoImage(Image.open("image/icone.ico"))
        self.iconphoto(True, icon)
        
        self.title("Parc IT - Gestion")
        self.geometry("1440x900")
        self.configure(bg=COLORS["bg_main"])
        self.protocol("WM_DELETE_WINDOW", self.close_app)
        # DataFrame

        self.df = get_all_equipements(DB_PATH)
        self.create_menu()
        # Styles TTK
        self.style = ttk.Style()
        try:
            self.style.theme_use('clam')
        except:
            pass 
        #style globale des champs de saisie et les liste de l'application objectif eviter la repitition 
        self.style.configure("TEntry", padding=5, relief="flat", fieldbackground="#f9fafb")
        self.style.configure("TCombobox", padding=5)
        # cree la bare de menu et desactive la taille par defaut de tikenter (l'affichage selon  le contenu est desactive)
        self.sidebar = tk.Frame(self, bg=COLORS["bg_sidebar"], width=250, highlightthickness=1, highlightbackground=COLORS["border"])
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        #cree la zone principale de l'application 
        self.main_area = tk.Frame(self, bg=COLORS["bg_main"])
        self.main_area.pack(side="right", fill="both", expand=True)

        # Contenu Sidebar
        tk.Label(self.sidebar, text="💻 Parc IT", font=("Segoe UI", 20, "bold"), bg="white", fg="black").pack(anchor="w", padx=20, pady=(30, 20))
        
        self.create_nav_btn("Tableau de bord", "📊", lambda: self.show_page("dashboard"))
        self.create_nav_btn("Ajouter équipement", "＋", lambda: self.show_page("add"))
        self.create_nav_btn("Équipements IT", "🖥️", lambda: self.show_page("list"))
        # garder toutes les pages en mémoire sans les recréer à chaque fois.objectif (eviter de recree a chaque fois )
        self.frames = {}
        self.current_frame = None
        
        self.show_page("dashboard")
    
    def create_menu(self):
        menubar = tk.Menu(self)

        menu_aide = tk.Menu(menubar, tearoff=0)

        menu_aide.add_command(
            label="Documentation",
            command=self.open_documentation
        )

        menu_aide.add_separator()

        menu_aide.add_command(
            label="À propos",
            command=self.show_about
        )

        menubar.add_cascade(label="Aide", menu=menu_aide)
        self.config(menu=menubar)
    def open_documentation(self):
        url = "https://massi273.github.io/"   
        try:
            webbrowser.open_new_tab(url)
        except Exception:
            messagebox.showerror(
                "Erreur",
                "Impossible d'ouvrir la documentation."
            )

    def show_about(self):
        # Crée une fenêtre Toplevel
        about_win = tk.Toplevel(self)
        about_win.title("À propos")
        about_win.geometry("400x250")
        about_win.resizable(False, False)
        about_win.configure(bg="white")
        about_win.transient(self)  # fenêtre liée à la principale
        about_win.grab_set()       # focus sur cette fenêtre

        # ----- Contenu -----
        tk.Label(about_win,text="Parc IT – Gestion des équipements",font=("Segoe UI", 14, "bold"),fg=COLORS["primary"],bg="white")\
                 .pack(pady=(20, 10))

        tk.Label(about_win,text="Version 1.0", font=("Segoe UI", 10), bg="white")\
        .pack()

        tk.Label(about_win,text="Développé avec Python (Tkinter) & SQLite",font=("Segoe UI", 10), bg="white")\
            .pack(pady=(5,5))

        tk.Label(about_win,text="Développé par BRAKNI Massinissa & OUDNI Amel",font=("Segoe UI", 10), bg="white")\
            .pack(pady=(5,10))

        tk.Label(about_win,text="© 2026",font=("Segoe UI", 9, "italic"),fg="gray",bg="white")\
            .pack(side="bottom", pady=15)

        # Bouton 
        tk.Button(about_win,text="Fermer",width=12,bg=COLORS["primary"],fg="white",font=("Segoe UI", 10, "bold"),relief="flat",command=about_win.destroy )\
            .pack(side="bottom", pady=10)


    #Ajouter un texte indicatif dans un champ
    def add_placeholder(self, entry, text, color="gray"):
            entry.insert(0, text)
            entry.config(foreground=color)

            def on_focus_in(event):
                if entry.get() == text:
                    entry.delete(0, tk.END)
                    entry.config(foreground="black")

            def on_focus_out(event):
                if not entry.get():
                    entry.insert(0, text)
                    entry.config(foreground=color)

            entry.bind("<FocusIn>", on_focus_in)
            entry.bind("<FocusOut>", on_focus_out)
            
    def open_calendar(self, target_entry):
        cal_win = tk.Toplevel(self)
        cal_win.transient(self)
        cal_win.grab_set()
        cal_win.title("Choisir une date")
        cal_win.resizable(False, False)

        cal = Calendar(cal_win,selectmode="day",date_pattern="dd/MM/yyyy",maxdate=date.today() )
        cal.pack(padx=15, pady=15)

        def select_date():
            target_entry.delete(0, tk.END)
            target_entry.insert(0, cal.get_date())
            cal_win.destroy()

        tk.Button(cal_win,text="OK",command=select_date)\
            .pack(pady=(0, 15))

    def create_text_cell( self,parent,text,width,align="left",text_color="black",is_bold=False):
        frame = tk.Frame(parent, bg="white", width=width, height=50)
        frame.pack_propagate(False)
        frame.pack(side="left", padx=1)

        font_style = ("Segoe UI", 10, "bold") if is_bold else ("Segoe UI", 10)

        anchor = "w" if align == "left" else "center"

        label = tk.Label(
            frame,
            text=text,
            font=font_style,
            fg=text_color,
            bg="white",
            anchor=anchor
        )
        label.pack(fill="both", expand=True, padx=5)


    def create_nav_btn(self, text, icon, command):
        btn = tk.Button(self.sidebar, text=f"  {icon}   {text}", anchor="w",
                        font=("Segoe UI", 11), bg="white", fg="#4b5563",
                        activebackground="#eff6ff", activeforeground=COLORS["primary"],
                        relief="flat", bd=0, padx=20, pady=10, command=command)
        btn.pack(fill="x", pady=2)

    def close_app(self):
        reponse =messagebox.askyesno("Quitter","Voulez-vous vraiment quitter l'application ?")
        if not reponse :
            return
        if reponse:
            self.quit()
            self.destroy()

    def show_page(self, page_name):
        if self.current_frame:
            self.current_frame.destroy()

        self.current_frame = tk.Frame(self.main_area, bg=COLORS["bg_main"])
        self.current_frame.pack(fill="both", expand=True, padx=30, pady=30)

        if page_name == "dashboard":
            self.build_dashboard()
        elif page_name == "add":
            self.build_add_page()
        elif page_name == "list":
            self.build_list_page()
    
    # --- DASHBOARD ---
  

    def build_dashboard(self):
        tk.Label(self.current_frame,text="Tableau de bord",font=("Segoe UI", 24, "bold"),bg=COLORS["bg_main"])\
            .pack(anchor="w")

        tk.Label(self.current_frame,text="Vue d'ensemble de votre parc",font=("Segoe UI", 12),fg="gray",bg=COLORS["bg_main"])\
            .pack(anchor="w", pady=(0, 20))

        
        kpi_frame = tk.Frame(self.current_frame, bg=COLORS["bg_main"])
        kpi_frame.pack(fill="x", pady=(0, 20))

        
        stats = calculer_nombre_par_statut()
        derniers = get_derniers_equipements(7)
        

        dispo = stats.get("operationnel", 0)
        prete = stats.get("prete", 0)
        panne = stats.get("en panne", 0)
        hs =  stats.get("hors service", 0)
        total = get_total_equipment_c()

        self.create_kpi_card(kpi_frame, "Total équipements", total, "💻", "#eff6ff", "#3b82f6")
        self.create_kpi_card(kpi_frame, "Opérationnel", dispo, "✔", "#dcfce7", COLORS["success"])
        self.create_kpi_card(kpi_frame, "Prêté", prete, "👤", "#ffedd5", COLORS["warning"])
        self.create_kpi_card(kpi_frame, "Hors Service", hs, "⚠️", "#fee2e2", COLORS["out"])
        self.create_kpi_card(kpi_frame, "En panne", panne, "✖", "#fee2e2", COLORS["danger"])

        # =========================
        # BAS DE PAGE
        # =========================
        bottom_frame = tk.Frame(self.current_frame, bg=COLORS["bg_main"])
        bottom_frame.pack(fill="both", expand=True)

        # -------- GRAPHIQUE --------
        graph_card = tk.Frame(bottom_frame,bg="white",highlightthickness=1,highlightbackground=COLORS["border"])
        graph_card.pack(side="left", fill="both", expand=True, padx=(0, 10))

        tk.Label(graph_card,text="Statuts des équipements", font=("Segoe UI", 12, "bold"),bg="white")\
            .pack(anchor="w", padx=15, pady=15)

        fig, ax = plt.subplots(figsize=(4, 3), dpi=100)

        categories = ["Opérationnel", "Prêté", "En panne","Hors service"]
        valeurs = [dispo, prete, panne, hs]
        couleurs = [COLORS["success"], COLORS["warning"], COLORS["danger"],COLORS["out"]]

        ax.bar(categories, valeurs, color=couleurs, width=0.5)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_visible(False)
        ax.spines["bottom"].set_visible(False)

        ax.yaxis.grid(True, color="#EEE")

        canvas = FigureCanvasTkAgg(fig, master=graph_card)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)

        # -------- ACTIVITÉ RÉCENTE --------
        act_card = tk.Frame(bottom_frame,bg="white",highlightthickness=1,highlightbackground=COLORS["border"])
        act_card.pack(side="right", fill="both", expand=True, padx=(10, 0))

        tk.Label(act_card,text="Activité récente",font=("Segoe UI", 12, "bold"),bg="white")\
            .pack(anchor="w", padx=15, pady=15)
        if not derniers:
            tk.Label(
                act_card,
                text="Aucun équipement ajouté récemment",
                bg="white",
                fg="gray"
            ).pack(pady=10)
            return

        for eq in derniers:
           
            
            f = tk.Frame(act_card, bg="white")
            f.pack(fill="x", padx=15, pady=5)

            tk.Label(f, text="💻", bg="#eff6ff", fg="#3b82f6", width=3)\
                .pack(side="left")

            tk.Label(
                f,
                text=f" {eq['modele']}",
                font=("Segoe UI", 10, "bold"),
                bg="white"
            ).pack(side="left")

            statut = eq["statut"]
            if statut.lower() == "opérationnel":
                coll = COLORS["success"]
            elif statut.lower() == "prêté":
                coll = COLORS["warning"]
            elif statut.lower() == "en panne":
                coll = COLORS["danger"]
            elif statut.lower() == "hors service" :
                coll = COLORS["out"]

            tk.Label(f,text=statut,fg=coll,bg="white",font=("Segoe UI", 9))\
                .pack(side="right")

            tk.Frame(act_card, bg="#f3f4f6", height=1)\
                .pack(fill="x", padx=15)
            # --- CARTE KPI ---
    def create_kpi_card(self, parent, title, value, icon, bg_icon, fg_icon):
        card = tk.Frame(parent,bg="white",highlightthickness=1, highlightbackground=COLORS["border"],width=220,height=110,padx=20, pady=20)

        card.pack(side="left", padx=5)
        card.pack_propagate(False)  #

        top = tk.Frame(card, bg="white")
        top.pack(fill="x")

        tk.Label(top,text=title,fg="gray",font=("Segoe UI", 10),bg="white")\
            .pack(side="left")

        tk.Label(top,text=icon,fg=fg_icon,bg=bg_icon,width=3,height=1)\
            .pack(side="right")

        tk.Label(card,text=str(value),font=("Segoe UI", 20, "bold"),bg="white")\
            .pack(anchor="w", pady=(10, 0))


    def submit_form(self):
            try:
                data = {
                    "Nom": self.entries["Nom"].get().strip(),
                    "Serie": self.entries["Serie"].get().strip(),
                    "Type": self.entries["Type"].get(),
                    "Marque": self.entries["Marque"].get(),
                    "Date": self.entries["Date"].get().strip(),  # ✔️ déjà convertie
                    "Localisation": self.entries["Localisation"].get().strip(),
                    "Modele": self.entries["Modele"].get().strip(),
                    "Statut": self.entries["Statut"].get()
                }

             
                ajouter_equipement(data)

                
                messagebox.showinfo("Succès", "Équipement ajouté avec succès")

               
                for widget in self.entries.values():
                    if isinstance(widget, ttk.Combobox):
                        widget.set("")
                    else:
                        widget.delete(0, tk.END)

                self.reload_dashboard()
                self.show_page("dashboard")

            except Exception as e:
                messagebox.showerror("Erreur", str(e))

                
    

    # =========================================================================
    # PAGE 2 : AJOUTER (FORMULAIRE LARGE SUR 2 COLONNES)
    # =========================================================================
    def build_add_page(self):
        tk.Label(self.current_frame, text="Nouvel équipement", font=("Segoe UI", 20, "bold"), bg=COLORS["bg_main"]).pack(anchor="w", pady=(0, 20))
        
        card = tk.Frame(self.current_frame, bg="white", highlightthickness=1, highlightbackground=COLORS["border"], padx=40, pady=40)
        card.pack(fill="both", expand=True)

        form = tk.Frame(card, bg="white")
        form.pack()

        self.entries = {}

        # =========================
        # NOM
        # =========================
        tk.Label(form, text="Nom", bg="white", font=("Segoe UI", 10, "bold"))\
            .grid(row=0, column=0, sticky="w", pady=(10, 5), padx=(0, 40))
        self.entries["Nom"] = ttk.Entry(form, width=45)
        self.entries["Nom"].grid(row=1, column=0, sticky="w", pady=(0, 20), padx=(0, 40))
        self.add_placeholder(self.entries["Nom"], "Entrer le Nom... ")

        # =========================
        # SERIE
        # =========================
        tk.Label(form, text="Serie", bg="white", font=("Segoe UI", 10, "bold"))\
            .grid(row=0, column=2, sticky="w", pady=(10, 5))
        self.entries["Serie"] = ttk.Entry(form, width=45)
        self.entries["Serie"].grid(row=1, column=2, sticky="w", pady=(0, 20))
        self.add_placeholder(self.entries["Serie"], "Entrer sa serie... ")

        # =========================
        # TYPE
        # =========================
        tk.Label(form, text="Type", bg="white", font=("Segoe UI", 10, "bold")) \
            .grid(row=2, column=0, sticky="w", pady=(0, 5), padx=(0, 40))
        type_combo = ttk.Combobox(form, width=43, state="readonly")
        type_combo["values"] = get_types_c()
        type_combo.grid(row=3, column=0, sticky="w", pady=(0, 20), padx=(0, 40))
        type_combo.set("Definir son type de l'equipement...")
        self.entries["Type"] = type_combo

        # =========================
        # DATE D'ACHAT
        # =========================
        tk.Label(form, text="Date d'achat", bg="white", font=("Segoe UI", 10, "bold"))\
            .grid(row=2, column=2, sticky="w", pady=(0, 5))
        date_frame = tk.Frame(form, bg="white")
        date_frame.grid(row=3, column=2, sticky="w", pady=(0, 20))
        date_entry = ttk.Entry(date_frame, width=40)
        date_entry.pack(side="left")
        self.entries["Date"] = date_entry
        tk.Button(date_frame, text="📅", width=3, relief="flat", cursor="hand2",
                command=lambda: self.open_calendar(date_entry))\
            .pack(side="left", padx=5)

        # =========================
        # MARQUE
        # =========================
        tk.Label(form, text="Marque", bg="white", font=("Segoe UI", 10, "bold")) \
            .grid(row=4, column=0, sticky="w", pady=(0, 5), padx=(0, 40))
        marque_combo = ttk.Combobox(form, width=43, state="readonly")
        marque_combo.grid(row=5, column=0, sticky="w", pady=(0, 20), padx=(0, 40))
        marque_combo.set("Définir sa marque...")
        self.entries["Marque"] = marque_combo

        # Liaison Type → Marque
        self.entries["Type"].bind("<<ComboboxSelected>>",
                                lambda e: on_type_selected(e, self.entries["Type"], self.entries["Marque"]))

        # =========================
        # LOCALISATION (AUTOCOMPLETE)
        # =========================
        tk.Label(form, text="Localisation", bg="white", font=("Segoe UI", 10, "bold"))\
            .grid(row=4, column=2, sticky="w", pady=(0, 5))
        self.localisation_var = tk.StringVar()
        entry_loc = ttk.Entry(form, width=45, textvariable=self.localisation_var)
        entry_loc.grid(row=5, column=2, sticky="w")
        self.entries["Localisation"] = entry_loc
        self.add_placeholder(entry_loc, "Entrer sa localisation... ")

        # Listbox flottante
        listbox_loc = tk.Listbox(self.current_frame, width=45, height=5, activestyle="none", borderwidth=1, relief="solid")
        listbox_loc.place_forget()
        

        def show_listbox_under_entry():
            x = entry_loc.winfo_rootx() - self.current_frame.winfo_rootx()
            y = entry_loc.winfo_rooty() - self.current_frame.winfo_rooty()
            h = entry_loc.winfo_height()
            listbox_loc.place(x=x, y=y + h, width=entry_loc.winfo_width())

        # Fonction pour fermer la Listbox si le focus est perdu ailleurs
        def hide_listbox(event=None):
            current_focus = self.current_frame.focus_get()
            if current_focus not in (entry_loc, listbox_loc):
                listbox_loc.place_forget()
        self.enter_count_loc = 0

        def on_listbox_select(event=None):
            # Compteur  ment pour la touche Entrée
            if event and event.type == tk.EventType.KeyPress:
                self.enter_count_loc += 1
                self.after(400, reset_enter_loc)

            # Sélection normale (clic ou Entrée)
            on_localisation_select(event, self.localisation_var, listbox_loc)

            # Double Entrée → enregistrer
            if self.enter_count_loc == 2:
                self.enter_count_loc = 0
                self.submit_form()
                return "break"

        def reset_enter_loc():
            self.enter_count_loc = 0

        # Bindings principaux
        entry_loc.bind("<KeyRelease>", lambda e: (on_localisation_keyrelease(e, self.localisation_var, listbox_loc, entry_loc, self),
                                                show_listbox_under_entry()))
        entry_loc.bind("<Down>", lambda e: localisation_focus_listbox(listbox_loc))
        entry_loc.bind("<Escape>", lambda e: listbox_loc.place_forget())
        entry_loc.bind("<FocusOut>", hide_listbox)  # ferme si focus perdu

        listbox_loc.bind("<Up>", lambda e: localisation_move_up(e, listbox_loc))
        listbox_loc.bind("<Down>", lambda e: localisation_move_down(e, listbox_loc))
        listbox_loc.bind("<Return>", on_listbox_select)
        
        listbox_loc.bind("<ButtonRelease-1>", on_listbox_select)
        listbox_loc.bind("<Escape>", lambda e: listbox_loc.place_forget())
        listbox_loc.bind("<FocusOut>", hide_listbox) 

                # =========================
        # MODELE
        # =========================
        tk.Label(form, text="Modele", bg="white", font=("Segoe UI", 10, "bold"))\
            .grid(row=6, column=0, sticky="w", pady=(0, 5), padx=(0, 40))
        self.entries["Modele"] = ttk.Entry(form, width=45)
        self.entries["Modele"].grid(row=7, column=0, sticky="w", pady=(0, 20), padx=(0, 40))
        self.add_placeholder(self.entries["Modele"], "Entrer son modele ...... ")

        # =========================
        # STATUT
        # =========================
        tk.Label(form, text="Statut", bg="white", font=("Segoe UI", 10, "bold"))\
            .grid(row=6, column=2, sticky="w", pady=(0, 5))
        statut_combo = ttk.Combobox(form, values=get_status_c(), width=43, state="readonly")
        statut_combo.grid(row=7, column=2, sticky="w", pady=(0, 20))
        statut_combo.set("Définir son type")
        self.entries["Statut"] = statut_combo

        # =========================
        # BOUTON ENREGISTRER
        # =========================
        btn_save = tk.Button(card, text="Enregistrer", bg=COLORS["primary"], fg="white",
                            font=("Segoe UI", 11, "bold"), relief="flat",
                            activebackground=COLORS["primary"], activeforeground="white",
                            cursor="hand2", padx=40, pady=12, command=self.submit_form)
        btn_save.pack(pady=30)

      

        # =========================
        # BIND NAVIGATION CLAVIER
        # =========================
        self.widgets_order = [
            self.entries["Nom"],
            self.entries["Serie"],
            self.entries["Type"],
            self.entries["Date"],
            self.entries["Marque"],
            self.entries["Localisation"],
            self.entries["Modele"],
            self.entries["Statut"],
        ]

        def focus_next(event):
            try:
                idx = self.widgets_order.index(event.widget)
                next_widget = self.widgets_order[(idx + 1) % len(self.widgets_order)]
                next_widget.focus_set()
            except ValueError:
                pass
            return "break"

        def focus_prev(event):
            try:
                idx = self.widgets_order.index(event.widget)
                prev_widget = self.widgets_order[(idx - 1) % len(self.widgets_order)]
                prev_widget.focus_set()
            except ValueError:
                pass
            return "break"

        for w in self.widgets_order:
            w.bind("<Right>", focus_next)  
            w.bind("<Left>", focus_prev) 
            w.bind("<Return>", focus_next)  # Entrée passe au champ suivant

        # Focus initial
        self.entries["Nom"].focus_set()

    # =========================
    # SUBMIT
    # =========================
    def build_list_page(self):
        
        tk.Label(
        self.current_frame,text="Équipements IT",font=("Segoe UI", 24, "bold"), bg=COLORS["bg_main"])\
            .pack(anchor="w", pady=(0, 20))

        
        # FILTRES
        
        filter_frame = tk.Frame(self.current_frame,bg="white",highlightthickness=1,highlightbackground=COLORS["border"],padx=10,pady=10)
        filter_frame.pack(fill="x", pady=(0, 20))

        # 🔍 Recherche
        tk.Label(filter_frame, text="🔍", bg="white").pack(side="left")

        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(filter_frame,textvariable=self.search_var,width=25)
        search_entry.pack(side="left", padx=10, ipady=3)
        search_entry.bind("<KeyRelease>", lambda e: self.refresh_table())
        self.search_placeholder = "Rechercher par type..."
        self.add_placeholder(search_entry, self.search_placeholder) 

        # 🔃 Tri
        tk.Label(filter_frame,text="Trier ",bg="white",font=("Segoe UI", 9, "bold"),fg="#6b7280")\
            .pack(side="left", padx=(15, 5))

        self.sort_var = tk.StringVar(value="Plus récent")
        sort_combo = ttk.Combobox(filter_frame,textvariable=self.sort_var,values=["Plus récent", "Plus ancien", "Nom (A-Z)", "Nom (Z-A)"],state="readonly", width=12)
        sort_combo.pack(side="left", padx=5)
        sort_combo.bind("<<ComboboxSelected>>", lambda e: self.refresh_table())

        # 📦 Filtre Type
        tk.Label(filter_frame, text="Statut",bg="white",font=("Segoe UI", 9, "bold"),fg="#6b7280")\
            .pack(side="left", padx=(15, 5))
        self.type_filter_var = tk.StringVar(value="Tous")
        type_combo = ttk.Combobox( filter_frame,textvariable=self.type_filter_var,values=["Tous", "Opérationnel","En panne", "Hors service","Prêté"],state="readonly",width=12)
        type_combo.pack(side="left", padx=5)
        type_combo.bind("<<ComboboxSelected>>", lambda e: self.refresh_table())

       
        # TABLEAU
    
        table_container = tk.Frame(self.current_frame,bg="white", highlightthickness=1,highlightbackground=COLORS["border"])
        table_container.pack(fill="both", expand=True)

        # En-têtes
        header = tk.Frame(table_container, bg="#f9fafb", height=40)
        header.pack(fill="x")

        self.COL_CONFIG = [("Serie",100),("Type", 135),("Marque", 100),("Modèle", 150),("Localisation", 170),("Statut", 300),("Action",430)]

        for col_name, px_width in self.COL_CONFIG:
            frame = tk.Frame(header, bg="#f9fafb", width=px_width, height=40)
            frame.pack_propagate(False)
            frame.pack(side="left", padx=1)

            align = "center" if col_name in ["Statut", "Action"] else "w"
            pad = 10 if align == "w" else 0

            tk.Label(frame,text=col_name,bg="#f9fafb", font=("Segoe UI", 10, "bold"))\
                .pack(fill="both", expand=True, padx=pad, anchor=align)

        # Zone scrollable
        self.scroll_area = ScrollableFrame(table_container, bg_color="white")
        self.scroll_area.pack(fill="both", expand=True)

        # Chargement initial
        self.refresh_table()

    def refresh_table(self):
        
        if not hasattr(self, "scroll_area"):
            return

      
        # NETTOYAGE TABLE
      
        for widget in self.scroll_area.scrollable_frame.winfo_children():
            if widget.winfo_exists():
                widget.destroy()

     
        # FILTRES & TRI
        
        query = self.search_var.get().lower().strip()

        if query == self.search_placeholder.lower():
            query = ""

        type_filter = self.type_filter_var.get()
        sort_option = self.sort_var.get()

        df_sorted = self.df.copy()

        # Filtre par STATUT
        if type_filter != "Tous":
            df_sorted = df_sorted[df_sorted["Statut"] == type_filter]

        # Tri
        if sort_option == "Nom (A-Z)":
            df_sorted = df_sorted.sort_values(by="Type", ascending=True)
        elif sort_option == "Nom (Z-A)":
            df_sorted = df_sorted.sort_values(by="Type", ascending=False)
        elif sort_option == "Plus récent":
            df_sorted = df_sorted.sort_index(ascending=False)
        elif sort_option == "Plus ancien":
            df_sorted = df_sorted.sort_index(ascending=True)

        # REMPLISSAGE TABLE

        for _, row in df_sorted.iterrows():

            # Recherche textuelle
            query = query.lower().strip()

            if query:
                if not (
                    query in str(row["Type"]).lower()
                    or query in str(row["Localisation"]).lower()
                    or query in str(row["Statut"]).lower()
                    or query in str(row["Serie"]).lower()
                ):
                    continue


            id_equipement = row["id_equipement"]

            row_frame = tk.Frame(self.scroll_area.scrollable_frame, bg="white",height=50)
            row_frame.pack(fill="x")

            # Colonnes texte
            self.create_text_cell(row_frame,row["Serie"],150)
            self.create_text_cell(row_frame, row["Type"], 100)
            self.create_text_cell(row_frame, row["Marque"], 120)
            self.create_text_cell(row_frame, row["Modele"], 150)
            self.create_text_cell(row_frame, row["Localisation"], 120)

            # Statut avec couleur
            statut = row["Statut"]
             
            if statut.lower() == "opérationnel":
                col = COLORS["success"]
            elif statut.lower() == "prêté":
                col = COLORS["warning"]
            elif statut.lower() == "en panne":
                col = COLORS["danger"]
            elif statut.lower() == "hors service" :
                col = COLORS["out"]


            self.create_text_cell(row_frame,statut,350,align="center",text_color=col,is_bold=True)

            # =========================
            # ACTIONS
            # =========================
            act_frame = tk.Frame(row_frame,bg="white",width=130,height=50)
            act_frame.pack_propagate(False)
            act_frame.pack(side="left", padx=1)

            btns = tk.Frame(act_frame, bg="white")
            btns.place(relx=0.5, rely=0.5, anchor="center")
        
            tk.Button(btns, text="    👁️", bg="white", relief="flat", font=("Apple Color Emoji", 11),
                width=2, anchor="center", command=lambda eid=id_equipement: self.view_equipment(eid))\
            .pack(side="left", padx=2)

            tk.Button(btns,text="✏️",bg="white",relief="flat",font=("Apple Color Emoji", 11),command=lambda eid=id_equipement: self.edit_equipment(eid))\
                .pack(side="left", padx=2)

            tk.Button(btns,text="🗑️",bg="white",fg="red",relief="flat",font=("Apple Color Emoji", 11),command=lambda eid=id_equipement: self.confirm_delete(eid))\
                .pack(side="left", padx=2)

            # Séparateur
            tk.Frame(
                self.scroll_area.scrollable_frame,
                bg="#f3f4f6",
                height=1
            ).pack(fill="x")


    def view_equipment(self, id_equipement):
        try:
            from controller import get_equipement_details_controller, get_photos_by_type_controller
            row = get_equipement_details_controller(id_equipement)
        except Exception as e:
            messagebox.showerror("Erreur", str(e))
            return

        view_win = tk.Toplevel(self)
        view_win.title("Détails de l'équipement")
        view_win.geometry("500x750")
        view_win.configure(bg="white")
        view_win.transient(self)
        view_win.grab_set()

        btn_frame = tk.Frame(view_win, bg="white", pady=20)
        btn_frame.pack(side="bottom", fill="x")

        tk.Button(btn_frame, text="QUITTER", bg=COLORS["danger"], fg="white",
                font=("Segoe UI", 11, "bold"), relief="flat",
                padx=40, pady=10, command=view_win.destroy).pack()

        # ===== NOM DE L'ÉQUIPEMENT =====
        tk.Label(view_win, text=row["Nom"], font=("Segoe UI", 18, "bold"), fg=COLORS["primary"], bg="white").pack(pady=(25, 10))

    

        image_frame = tk.Frame(view_win, bg="white", pady=10)
        image_frame.pack()

        img_label = tk.Label(image_frame, bg="white")
        img_label.pack()

        photos = get_photos_by_type_controller(row["Type"])

        if photos and os.path.exists(photos[0]):
            img = Image.open(photos[0]).resize((220, 220), Image.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            img_label.config(image=photo)
            img_label.image = photo
        else:
            img_label.config(text="Aucune image disponible", fg="gray",
                            bg="white", font=("Segoe UI", 10, "italic"))

        # ===== DÉTAILS =====
        details_frame = tk.Frame(view_win, bg="white", padx=40, pady=20)
        details_frame.pack(fill="both", expand=True)

        # Configuration de la grille (CENTRAGE)
        details_frame.grid_columnconfigure(0, weight=1)
        details_frame.grid_columnconfigure(1, minsize=60)  # espace entre colonnes
        details_frame.grid_columnconfigure(2, weight=1)

        fields = [
            ("Type", "Type"),
            ("Marque", "Marque"),
            ("Modèle", "Modele"),
            ("N° Série", "Serie"),
            ("Localisation", "Localisation"),
            ("Date d'achat", "Date"),
        ]

        for i, (label, key) in enumerate(fields):
            r, c = divmod(i, 2)
            col = 0 if c == 0 else 2

            # Label titre
            tk.Label(
                details_frame,
                text=label.upper(),
                font=("Segoe UI", 8, "bold"),
                fg="gray",
                bg="white"
            ).grid(row=r * 2, column=col, pady=(15, 0))

            # Valeur
            tk.Label(
                details_frame,
                text=str(row.get(key, "N/A")),
                font=("Segoe UI", 11),
                bg="white"
            ).grid(row=r * 2 + 1, column=col)

        # =========================
        # STATUT (CENTRÉ EN BAS)
        # =========================
        statut = row.get("Statut", "N/A")

        statut_color = (
            COLORS["success"] if statut == "Opérationnel" else
            COLORS["warning"] if statut == "Prêté" else
            COLORS["danger"] if statut == "En panne" else
            COLORS["out"]
        )

        statut_frame = tk.Frame(details_frame, bg="white")
        statut_frame.grid(
            row=(len(fields) // 2 + 1) * 2,
            column=0,
            columnspan=3,
            pady=(30, 10)
        )

        tk.Label(
            statut_frame,
            text="STATUT",
            font=("Segoe UI", 9, "bold"),
            fg="gray",
            bg="white"
        ).pack()

        tk.Label(
            statut_frame,
            text=statut,
            font=("Segoe UI", 13, "bold"),
            fg=statut_color,
            bg="white"
        ).pack()



      

    def edit_equipment(self, id_equipement):
        row_data = self.df[self.df["id_equipement"] == id_equipement].iloc[0]

        edit_window = tk.Toplevel(self)
        edit_window.title("Modifier l'équipement")
        edit_window.geometry("460x620")
        edit_window.configure(bg="white")
        edit_window.transient(self)
        edit_window.grab_set()

        tk.Label(edit_window,text=f"Modifier : {row_data['Nom']}",font=("Segoe UI", 16, "bold"),bg="white",fg="#0061ff")\
            .pack(pady=(20, 10))

        form = tk.Frame(edit_window, bg="white")
        form.pack(padx=50, pady=10, fill="both", expand=True)

        self.edit_entries = {}
        initial_values = row_data.to_dict()

        # =========================
        # DETECTION DES CHANGEMENTS
        # =========================
        def check_changes():
            for key, widget in self.edit_entries.items():
                current = widget.get().strip()
                original = str(initial_values.get(key, "")).strip()
                if current != original:
                    btn_save.config(state="normal", bg="#0061ff")
                    return
            btn_save.config(state="disabled", bg="#9ca3af")

        # =========================
        # AJOUT CHAMP
        # =========================
        def add_field(label, key, row, combo=False, values=None):
            tk.Label(form,text=label,font=("Segoe UI", 10, "bold"),bg="white")\
                .grid(row=row, column=0, sticky="w", pady=8)

            if combo:
                widget = ttk.Combobox(form, width=28,state="readonly",values=values or [])
                widget.set(row_data.get(key, ""))
                widget.bind("<<ComboboxSelected>>", lambda e: check_changes())
            else:
                widget = ttk.Entry(form, width=30)
                widget.insert(0, row_data.get(key, ""))
                widget.bind("<KeyRelease>", lambda e: check_changes())

            widget.grid(row=row, column=1, pady=8, sticky="w")
            self.edit_entries[key] = widget
            return widget

        # =========================
        # CHAMPS
        # =========================
        add_field("Nom", "Nom", 0)

        type_combo = add_field("Type","Type", 1, combo=True,values=get_types_c()
        )

        marque_combo = add_field("Marque","Marque",2,combo=True)

        add_field("Modèle", "Modele", 3)
        add_field("N° Série", "Serie", 4)

       
        # =============================
        # LOCALISATION (AUTOCOMPLETE)
        # =============================

    
        tk.Label(
            form,
            text="Localisation",
            font=("Segoe UI", 10, "bold"),
            bg="white"
        ).grid(row=5, column=0, sticky="w", pady=8)

        self.localisation_var = tk.StringVar(value=row_data.get("Localisation", ""))

        entry_loc = ttk.Entry(
            form,
            width=30,
            textvariable=self.localisation_var
        )
        entry_loc.grid(row=5, column=1, sticky="w", pady=8)

        self.edit_entries["Localisation"] = entry_loc


        # ===== Listbox flottante =====
        listbox_loc = tk.Listbox(
            edit_window,
            width=30,
            height=5,
            activestyle="none",
            borderwidth=1,
            relief="solid"
        )
        listbox_loc.place_forget()


        def show_listbox_under_entry():
            x = entry_loc.winfo_rootx() - edit_window.winfo_rootx()
            y = entry_loc.winfo_rooty() - edit_window.winfo_rooty()
            h = entry_loc.winfo_height()

            listbox_loc.place(
                x=x,
                y=y + h,
                width=entry_loc.winfo_width()
            )


        entry_loc.bind(
            "<KeyRelease>",
            lambda e: (
                on_localisation_keyrelease(
                    e,
                    self.localisation_var,
                    listbox_loc,
                    entry_loc,
                    self
                ),
                show_listbox_under_entry(),
                check_changes()
            )
        )

        listbox_loc.bind(
            "<ButtonRelease-1>",
            lambda e: (
                on_localisation_select(
                    e,
                    self.localisation_var,
                    listbox_loc
                ),
                check_changes()
            )
        )

        listbox_loc.bind(
            "<Return>",
            lambda e: (
                on_localisation_select(
                    e,
                    self.localisation_var,
                    listbox_loc
                ),
                check_changes()
            )
        )

        entry_loc.bind("<Down>", lambda e: localisation_focus_listbox(listbox_loc))
        listbox_loc.bind("<Up>", lambda e: localisation_move_up(e, listbox_loc))
        listbox_loc.bind("<Down>", lambda e: localisation_move_down(e, listbox_loc))

        entry_loc.bind("<Escape>", lambda e: listbox_loc.place_forget())
        listbox_loc.bind("<Escape>", lambda e: listbox_loc.place_forget())


        #STATUT
        add_field( "Statut","Statut",6,combo=True,values=get_status_c())

        # TYPE → MARQUE
       
        type_combo.bind(
            "<<ComboboxSelected>>",
            lambda e: on_type_selected(e, type_combo, marque_combo)
        )

        if type_combo.get():
            on_type_selected(None, type_combo, marque_combo)
            marque_combo.set(row_data.get("Marque", ""))

      
        # SAUVEGARDE
       
        def save_changes():
            nouvelles = {k: v.get() for k, v in self.edit_entries.items()}
            anciennes = row_data.to_dict()

            try:
                modifier_equipement_controller(
                    id_equipement,
                    nouvelles,
                    anciennes
                )

                self.reload_dashboard()
                edit_window.destroy()
                messagebox.showinfo("Succès", "Modification enregistrée")

            except Exception as e:
                messagebox.showerror("Erreur", str(e))

     
        # BOUTONS
       
        btn_frame = tk.Frame(edit_window, bg="white")
        btn_frame.pack(pady=20)

        tk.Button(btn_frame,text="Annuler",width=12, bg="#f3f4f6", relief="flat", pady=8, command=edit_window.destroy)\
            .pack(side="left", padx=15)

        btn_save = tk.Button(btn_frame,text="Enregistrer",width=12,bg="#9ca3af",fg="white",relief="flat",pady=8,font=("Segoe UI", 10, "bold"),state="disabled",command=save_changes)
        btn_save.pack(side="left", padx=15)


    def confirm_delete(self, id_equipement):
        response = messagebox.askyesno("Confirmation","⚠️ Voulez-vous vraiment supprimer cet équipement ?\nCette action est irréversible.")

        if not response:
            return

        try:

            supprimer_equipement_controller(id_equipement)

            # 🔁 Recharge les données depuis la DB
            self.df = get_all_equipements(DB_PATH)
                

            # 🔄 Rafraîchit la table
            self.refresh_table()

            messagebox.showinfo("Succès", "Équipement supprimé avec succès")

        except Exception as e:
            messagebox.showerror("Erreur", str(e))
    def reload_dashboard(self):
            # Recharge les données depuis la base
            self.df = get_all_equipements(DB_PATH)
            

            # Si on est sur le dashboard → on le reconstruit
            if self.current_frame:
                self.show_page("dashboard")
