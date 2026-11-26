import customtkinter as ctk
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageTk
from fpdf import FPDF
import json
import os
import sys
import webbrowser
from datetime import datetime, timedelta

DATA_FILE = "Gestore Scadenze_data.json"
LOGO_FILENAME = "logo_verde.jpg"

def resource_path(relative_path):
    """Restituisce il percorso assoluto della risorsa, compatibile sia con VS Code che con PyInstaller."""
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.dirname(os.path.abspath(__file__))
    
    full_path = os.path.join(base_path, relative_path)
    if not os.path.exists(full_path) and relative_path == "logo_verde.jpg":
        alt_path = os.path.join(base_path, "Logo verde.jpg")
        if os.path.exists(alt_path):
            return alt_path
    return full_path

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("green")

class PDFReport(FPDF):
    def __init__(self, logo_path=None):
        super().__init__()
        self.logo_path = logo_path

    def header(self):
        if self.logo_path and os.path.exists(self.logo_path):
            self.image(self.logo_path, x=10, y=8, w=18)
            self.set_x(32)
        self.set_font("Helvetica", "B", 16)
        self.set_text_color(26, 71, 49)  # Verde scuro coordinato al logo
        self.cell(0, 10, "Gestore Scadenze - Riepilogo Scadenze Documenti", border=0, ln=True)
        
        if self.logo_path and os.path.exists(self.logo_path):
            self.set_x(32)
        self.set_font("Helvetica", "I", 9)
        self.set_text_color(100, 100, 100)
        self.cell(0, 6, f"Report generato il {datetime.now().strftime('%d/%m/%Y alle %H:%M')}", border=0, ln=True)
        self.ln(8)
        self.set_draw_color(200, 200, 200)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, f"Pagina {self.page_no()}/{{nb}} - Gestore Scadenze Gestione Scadenze", align="C")


class GestoreScadenzeApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Gestore Scadenze - Gestore Scadenze Documenti")
        self.geometry("1150x720")
        self.minsize(950, 620)

        self.logo_path = resource_path(LOGO_FILENAME)
        self.set_window_icon()

        self.documents = []
        self.filtered_documents = []
        self.load_documents()

        self.create_widgets()
        self.refresh_dashboard()

    def set_window_icon(self):
        if os.path.exists(self.logo_path):
            try:
                img = Image.open(self.logo_path)
                photo = ImageTk.PhotoImage(img)
                self.wm_iconphoto(False, photo)
            except Exception:
                pass

    def get_relative_date(self, days):
        return (datetime.now() + timedelta(days=days)).strftime("%Y-%m-%d")

    def load_documents(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    self.documents = json.load(f)
                return
            except Exception:
                pass
        
        self.documents = [
            {"id": "demo-1", "title": "Carta d'Identità", "number": "CA98765ZY", "category": "Personale", "expiry": self.get_relative_date(15), "notes": "Rinnovo presso Anagrafe Comune"},
            {"id": "demo-2", "title": "Assicurazione Auto", "number": "Polizza #8849201", "category": "Veicoli", "expiry": self.get_relative_date(-5), "notes": "Targa: AA123BB - Generali"},
            {"id": "demo-3", "title": "Patente di Guida", "number": "U12345678X", "category": "Personale", "expiry": self.get_relative_date(340), "notes": "Categoria B"},
            {"id": "demo-4", "title": "Passaporto", "number": "YA0000000", "category": "Personale", "expiry": self.get_relative_date(25), "notes": "Richiede fototessera recente"},
            {"id": "demo-5", "title": "Abbonamento Palestra", "number": "Card #45", "category": "Salute", "expiry": self.get_relative_date(90), "notes": "Certificato medico da rinnovare a parte"}
        ]
        self.save_documents()

    def save_documents(self):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(self.documents, f, indent=2, ensure_ascii=False)

    def get_days_diff(self, expiry_str):
        today = datetime.now().date()
        expiry = datetime.strptime(expiry_str, "%Y-%m-%d").date()
        return (expiry - today).days

    def get_status_info(self, days_diff):
        if days_diff < 0:
            return "EXPIRED", "Scaduto", f"Scaduto da {abs(days_diff)} gg"
        elif days_diff <= 30:
            sub = "Scade Oggi!" if days_diff == 0 else f"Scade in {days_diff} gg"
            return "WARNING", "In Scadenza", sub
        else:
            return "VALID", "Valido", f"{days_diff} gg rimanenti"

    def create_widgets(self):
        # --- TOP BAR ---
        top_frame = ctk.CTkFrame(self, height=70, corner_radius=0)
        top_frame.pack(fill="x", padx=0, pady=0)

        brand_frame = ctk.CTkFrame(top_frame, fg_color="transparent")
        brand_frame.pack(side="left", padx=20, pady=10)

        if os.path.exists(self.logo_path):
            try:
                pil_img = Image.open(self.logo_path)
                logo_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(42, 50))
                logo_lbl = ctk.CTkLabel(brand_frame, image=logo_img, text="")
                logo_lbl.pack(side="left", padx=(0, 12))
            except Exception:
                pass

        title_box = ctk.CTkFrame(brand_frame, fg_color="transparent")
        title_box.pack(side="left")
        ctk.CTkLabel(title_box, text="Gestore Scadenze", font=ctk.CTkFont(size=22, weight="bold")).pack(anchor="w")
        ctk.CTkLabel(title_box, text="Gestore Scadenze Documenti", font=ctk.CTkFont(size=12), text_color="gray").pack(anchor="w")

        add_btn = ctk.CTkButton(top_frame, text="+ Nuovo Documento", command=lambda: self.open_modal(), font=ctk.CTkFont(weight="bold"), fg_color="#1a4731", hover_color="#133524")
        add_btn.pack(side="right", padx=20, pady=15)

        theme_btn = ctk.CTkOptionMenu(top_frame, values=["System", "Light", "Dark"], command=ctk.set_appearance_mode, width=100, fg_color="#2d6a4f", button_color="#1a4731")
        theme_btn.pack(side="right", padx=10, pady=15)

        # --- KPI CARDS ---
        kpi_frame = ctk.CTkFrame(self, fg_color="transparent")
        kpi_frame.pack(fill="x", padx=20, pady=(15, 10))
        kpi_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.kpi_total = self.create_kpi_card(kpi_frame, "TOTALE DOCUMENTI", "0", "#3b82f6", 0)
        self.kpi_valid = self.create_kpi_card(kpi_frame, "VALIDI", "0", "#10b981", 1)
        self.kpi_warning = self.create_kpi_card(kpi_frame, "IN SCADENZA (≤ 30 GG)", "0", "#f59e0b", 2)
        self.kpi_expired = self.create_kpi_card(kpi_frame, "GIÀ SCADUTI", "0", "#f43f5e", 3)

        # --- FILTERS BAR ---
        filter_frame = ctk.CTkFrame(self)
        filter_frame.pack(fill="x", padx=20, pady=10)

        self.search_var = ctk.StringVar()
        self.search_var.trace_add("write", lambda *args: self.apply_filters())
        search_entry = ctk.CTkEntry(filter_frame, textvariable=self.search_var, placeholder_text="🔍 Cerca documento o note...", width=230)
        search_entry.pack(side="left", padx=10, pady=10)

        self.status_var = ctk.StringVar(value="Tutti gli stati")
        status_menu = ctk.CTkOptionMenu(filter_frame, variable=self.status_var, values=["Tutti gli stati", "Validi", "In scadenza (≤30gg)", "Scaduti"], command=lambda _: self.apply_filters(), width=155, fg_color="#2d6a4f", button_color="#1a4731")
        status_menu.pack(side="left", padx=5, pady=10)

        self.cat_var = ctk.StringVar(value="Tutte le categorie")
        cat_menu = ctk.CTkOptionMenu(filter_frame, variable=self.cat_var, values=["Tutte le categorie", "Personale", "Veicoli", "Casa & Utenze", "Lavoro & Finanza", "Salute", "Altro"], command=lambda _: self.apply_filters(), width=165, fg_color="#2d6a4f", button_color="#1a4731")
        cat_menu.pack(side="left", padx=5, pady=10)

        self.sort_var = ctk.StringVar(value="Scadenza: Più vicina")
        sort_menu = ctk.CTkOptionMenu(filter_frame, variable=self.sort_var, values=["Scadenza: Più vicina", "Scadenza: Più lontana", "Nome: A-Z"], command=lambda _: self.apply_filters(), width=165, fg_color="#2d6a4f", button_color="#1a4731")
        sort_menu.pack(side="left", padx=5, pady=10)

        # Pulsanti PDF, Backup & Importa
        import_btn = ctk.CTkButton(filter_frame, text="Importa", width=75, fg_color="gray", command=self.import_backup)
        import_btn.pack(side="right", padx=(5, 10), pady=10)

        export_btn = ctk.CTkButton(filter_frame, text="Backup", width=75, fg_color="gray", command=self.export_backup)
        export_btn.pack(side="right", padx=5, pady=10)

        pdf_btn = ctk.CTkButton(filter_frame, text="🖨️ Stampa / PDF", width=115, fg_color="#1a4731", hover_color="#133524", command=self.export_pdf)
        pdf_btn.pack(side="right", padx=5, pady=10)

        # --- TABLE AREA ---
        table_frame = ctk.CTkFrame(self)
        table_frame.pack(fill="both", expand=True, padx=20, pady=(10, 10))

        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", rowheight=35, font=("Inter", 11))
        style.configure("Treeview.Heading", font=("Inter", 11, "bold"))

        columns = ("title", "number", "category", "expiry", "status", "notes")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="browse")

        self.tree.heading("title", text="Documento")
        self.tree.heading("number", text="Codice / Rif.")
        self.tree.heading("category", text="Categoria")
        self.tree.heading("expiry", text="Scadenza")
        self.tree.heading("status", text="Stato & Giorni")
        self.tree.heading("notes", text="Note")

        self.tree.column("title", width=210)
        self.tree.column("number", width=130)
        self.tree.column("category", width=130)
        self.tree.column("expiry", width=100, anchor="center")
        self.tree.column("status", width=180)
        self.tree.column("notes", width=260)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=10)
        scrollbar.pack(side="right", fill="y", padx=(0, 10), pady=10)

        # Action Buttons below table
        action_frame = ctk.CTkFrame(self, fg_color="transparent")
        action_frame.pack(fill="x", padx=20, pady=(0, 15))

        edit_btn = ctk.CTkButton(action_frame, text="✏️ Modifica Selezionato", fg_color="#2d6a4f", hover_color="#1a4731", command=self.edit_selected)
        edit_btn.pack(side="left", padx=(0, 10))

        del_btn = ctk.CTkButton(action_frame, text="🗑️ Elimina Selezionato", fg_color="#e11d48", hover_color="#be123c", command=self.delete_selected)
        del_btn.pack(side="left")

        info_lbl = ctk.CTkLabel(action_frame, text=f"Archivio locale: {os.path.abspath(DATA_FILE)}", text_color="gray", font=ctk.CTkFont(size=11))
        info_lbl.pack(side="right")

    def create_kpi_card(self, parent, title, value, color, col):
        card = ctk.CTkFrame(parent)
        card.grid(row=0, column=col, padx=5, sticky="ew")
        lbl_title = ctk.CTkLabel(card, text=title, font=ctk.CTkFont(size=11, weight="bold"), text_color=color)
        lbl_title.pack(anchor="w", padx=15, pady=(12, 0))
        lbl_val = ctk.CTkLabel(card, text=value, font=ctk.CTkFont(size=28, weight="bold"))
        lbl_val.pack(anchor="w", padx=15, pady=(2, 12))
        return lbl_val

    def refresh_dashboard(self):
        valid = warning = expired = 0
        for doc in self.documents:
            diff = self.get_days_diff(doc["expiry"])
            if diff < 0:
                expired += 1
            elif diff <= 30:
                warning += 1
            else:
                valid += 1

        self.kpi_total.configure(text=str(len(self.documents)))
        self.kpi_valid.configure(text=str(valid))
        self.kpi_warning.configure(text=str(warning))
        self.kpi_expired.configure(text=str(expired))
        self.apply_filters()

    def apply_filters(self):
        query = self.search_var.get().lower()
        status_map = {"Tutti gli stati": "ALL", "Validi": "VALID", "In scadenza (≤30gg)": "WARNING", "Scaduti": "EXPIRED"}
        target_status = status_map[self.status_var.get()]
        target_cat = self.cat_var.get()
        sort_by = self.sort_var.get()

        filtered = []
        for doc in self.documents:
            diff = self.get_days_diff(doc["expiry"])
            code, label, sub = self.get_status_info(diff)

            match_search = (query in doc["title"].lower() or 
                            query in doc.get("number", "").lower() or 
                            query in doc.get("notes", "").lower())
            match_status = (target_status == "ALL" or code == target_status)
            match_cat = (target_cat == "Tutte le categorie" or doc["category"] == target_cat)

            if match_search and match_status and match_cat:
                filtered.append(doc)

        if sort_by == "Scadenza: Più vicina":
            filtered.sort(key=lambda x: x["expiry"])
        elif sort_by == "Scadenza: Più lontana":
            filtered.sort(key=lambda x: x["expiry"], reverse=True)
        elif sort_by == "Nome: A-Z":
            filtered.sort(key=lambda x: x["title"].lower())

        self.filtered_documents = filtered

        for item in self.tree.get_children():
            self.tree.delete(item)

        for doc in filtered:
            diff = self.get_days_diff(doc["expiry"])
            _, label, sub = self.get_status_info(diff)
            formatted_date = datetime.strptime(doc["expiry"], "%Y-%m-%d").strftime("%d/%m/%Y")
            self.tree.insert("", "end", iid=doc["id"], values=(
                doc["title"],
                doc.get("number", ""),
                doc["category"],
                formatted_date,
                f"{label} ({sub})",
                doc.get("notes", "")
            ))

    def export_pdf(self):
        if not self.filtered_documents:
            messagebox.showinfo("Attenzione", "Nessun documento da esportare con i filtri attuali.")
            return

        default_name = f"Scadenze_Documenti_{datetime.now().strftime('%Y-%m-%d')}.pdf"
        path = filedialog.asksaveasfilename(defaultextension=".pdf", initialfile=default_name, filetypes=[("File PDF", "*.pdf")])
        if not path:
            return

        try:
            pdf = PDFReport(logo_path=self.logo_path if os.path.exists(self.logo_path) else None)
            pdf.alias_nb_pages()
            pdf.add_page()

            # Intestazione tabella PDF
            pdf.set_fill_color(26, 71, 49)
            pdf.set_text_color(255, 255, 255)
            pdf.set_font("Helvetica", "B", 9)

            col_widths = [48, 30, 32, 24, 56]
            headers = ["Documento", "Codice / Rif.", "Categoria", "Scadenza", "Stato"]

            for w, h in zip(col_widths, headers):
                pdf.cell(w, 8, h, border=1, align="C", fill=True)
            pdf.ln()

            # Righe tabella PDF
            pdf.set_font("Helvetica", "", 8.5)
            fill = False
            for doc in self.filtered_documents:
                diff = self.get_days_diff(doc["expiry"])
                code, label, sub = self.get_status_info(diff)
                formatted_date = datetime.strptime(doc["expiry"], "%Y-%m-%d").strftime("%d/%m/%Y")

                # Pulizia caratteri per encoding Latin-1 standard di FPDF
                def clean(txt):
                    return str(txt).encode("latin-1", "replace").decode("latin-1")

                if fill:
                    pdf.set_fill_color(242, 247, 244)
                else:
                    pdf.set_fill_color(255, 255, 255)

                pdf.set_text_color(30, 30, 30)
                pdf.cell(col_widths[0], 7, clean(doc["title"][:28]), border=1, fill=True)
                pdf.cell(col_widths[1], 7, clean(doc.get("number", "")[:18]), border=1, fill=True)
                pdf.cell(col_widths[2], 7, clean(doc["category"][:18]), border=1, fill=True)
                pdf.cell(col_widths[3], 7, formatted_date, border=1, align="C", fill=True)

                # Colore testo stato
                if code == "EXPIRED":
                    pdf.set_text_color(190, 18, 60)
                elif code == "WARNING":
                    pdf.set_text_color(180, 83, 9)
                else:
                    pdf.set_text_color(16, 120, 75)

                pdf.cell(col_widths[4], 7, clean(f"{label} - {sub}"), border=1, fill=True)
                pdf.ln()
                fill = not fill

            pdf.output(path)

            if messagebox.askyesno("PDF Generato", "Il file PDF è stato salvato con successo!\nVuoi aprirlo subito per visualizzarlo o stamparlo?"):
                webbrowser.open(f"file://{os.path.abspath(path)}")

        except Exception as e:
            messagebox.showerror("Errore PDF", f"Si è verificato un errore durante la creazione del PDF:\n{e}")

    def open_modal(self, doc=None):
        modal = ctk.CTkToplevel(self)
        modal.title("Modifica Documento" if doc else "Nuovo Documento")
        modal.geometry("450x480")
        modal.transient(self)
        modal.grab_set()

        ctk.CTkLabel(modal, text="Nome Documento *", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=20, pady=(15, 2))
        title_entry = ctk.CTkEntry(modal, placeholder_text="Es. Carta d'Identità...")
        title_entry.pack(fill="x", padx=20)

        ctk.CTkLabel(modal, text="Codice / N° Riferimento", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=20, pady=(10, 2))
        num_entry = ctk.CTkEntry(modal, placeholder_text="Es. CA12345AA")
        num_entry.pack(fill="x", padx=20)

        ctk.CTkLabel(modal, text="Categoria *", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=20, pady=(10, 2))
        cat_menu = ctk.CTkOptionMenu(modal, values=["Personale", "Veicoli", "Casa & Utenze", "Lavoro & Finanza", "Salute", "Altro"], fg_color="#2d6a4f", button_color="#1a4731")
        cat_menu.pack(fill="x", padx=20)

        ctk.CTkLabel(modal, text="Data Scadenza (AAAA-MM-GG) *", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=20, pady=(10, 2))
        exp_entry = ctk.CTkEntry(modal, placeholder_text="Es. 2027-05-20")
        exp_entry.pack(fill="x", padx=20)

        ctk.CTkLabel(modal, text="Note Aggiuntive", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=20, pady=(10, 2))
        notes_entry = ctk.CTkEntry(modal, placeholder_text="Note opzionali...")
        notes_entry.pack(fill="x", padx=20)

        if doc:
            title_entry.insert(0, doc["title"])
            num_entry.insert(0, doc.get("number", ""))
            cat_menu.set(doc["category"])
            exp_entry.insert(0, doc["expiry"])
            notes_entry.insert(0, doc.get("notes", ""))

        def save():
            title = title_entry.get().strip()
            expiry = exp_entry.get().strip()
            if not title or not expiry:
                messagebox.showerror("Errore", "Nome documento e Data scadenza sono obbligatori!", parent=modal)
                return
            try:
                datetime.strptime(expiry, "%Y-%m-%d")
            except ValueError:
                messagebox.showerror("Errore", "Formato data non valido. Usa AAAA-MM-GG (es. 2027-05-20).", parent=modal)
                return

            new_data = {
                "id": doc["id"] if doc else f"doc_{int(datetime.now().timestamp()*1000)}",
                "title": title,
                "number": num_entry.get().strip(),
                "category": cat_menu.get(),
                "expiry": expiry,
                "notes": notes_entry.get().strip()
            }

            if doc:
                for i, d in enumerate(self.documents):
                    if d["id"] == doc["id"]:
                        self.documents[i] = new_data
                        break
            else:
                self.documents.append(new_data)

            self.save_documents()
            self.refresh_dashboard()
            modal.destroy()

        btn_frame = ctk.CTkFrame(modal, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=25)
        ctk.CTkButton(btn_frame, text="Salva", fg_color="#1a4731", hover_color="#133524", command=save).pack(side="right", padx=(10, 0))
        ctk.CTkButton(btn_frame, text="Annulla", fg_color="gray", command=modal.destroy).pack(side="right")

    def edit_selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Attenzione", "Seleziona prima un documento dalla tabella.")
            return
        doc_id = selected[0]
        doc = next((d for d in self.documents if d["id"] == doc_id), None)
        if doc:
            self.open_modal(doc)

    def delete_selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Attenzione", "Seleziona prima un documento da eliminare.")
            return
        doc_id = selected[0]
        doc = next((d for d in self.documents if d["id"] == doc_id), None)
        if doc and messagebox.askyesno("Conferma", f"Vuoi eliminare '{doc['title']}'?"):
            self.documents = [d for d in self.documents if d["id"] != doc_id]
            self.save_documents()
            self.refresh_dashboard()

    def export_backup(self):
        path = filedialog.asksaveasfilename(defaultextension=".json", initialfile=f"Gestore Scadenze_backup_{datetime.now().strftime('%Y-%m-%d')}.json", filetypes=[("JSON files", "*.json")])
        if path:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(self.documents, f, indent=2, ensure_ascii=False)
            messagebox.showinfo("Backup", "Backup salvato con successo!")

    def import_backup(self):
        path = filedialog.askopenfilename(filetypes=[("JSON files", "*.json")])
        if path:
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, list):
                    self.documents = data
                    self.save_documents()
                    self.refresh_dashboard()
                    messagebox.showinfo("Importa", "Dati importati con successo!")
                else:
                    messagebox.showerror("Errore", "Formato file non valido.")
            except Exception as e:
                messagebox.showerror("Errore", f"Impossibile leggere il file: {e}")

if __name__ == "__main__":
    app = GestoreScadenzeApp()
    app.mainloop()