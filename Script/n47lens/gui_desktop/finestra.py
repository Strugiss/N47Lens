# -*- coding: utf-8 -*-
"""Finestra desktop di N47Lens (D18-F5): tkinter/ttk, sola stdlib.

Una schermata in italiano con configurazione guidata, «Analizza»,
avanzamento, report in sola lettura e salva/apri (report e configurazione).
Il run gira nel `Motore` (thread + coda); il main thread legge gli eventi in
`pompa_eventi` con `after(100)`: Tk non viene mai toccato dal worker.
Nessun token in titolo, messaggi, TOML o report.
"""

import copy
import queue
import sys
import tempfile
import time
import tkinter as tk
import webbrowser
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from typing import Literal

from .. import __version__, config, credenziali
from . import modello
from .modello import FASI, TOTALE_FASI, FormConfig

SFONDO = "#f7f6f2"
SUPERFICIE = "#ffffff"
TESTO = "#1a1a1a"
SECONDARIO = "#4a4a4a"
ACCENTO = "#f0b429"
ACCENTO_TESTO = "#8a6118"
BORDO = "#e3ded2"
ERRORE = "#8a1f1f"
OK = "#16651a"

_FONT = "DejaVu Sans" if sys.platform != "win32" else "Segoe UI"
_MONO = "DejaVu Sans Mono" if sys.platform != "win32" else "Consolas"

COMBO_LINGUE = {"Italiano": "it", "English": "en"}
LINGUA_COMBO = {"it": "Italiano", "en": "English"}
URL_TOKEN = "https://github.com/settings/personal-access-tokens/new"


class Dialoghi:
    """Dialoghi Tk standard (filedialog/messagebox), sostituibili nei test."""

    def errore(self, titolo: str, testo: str) -> None:
        messagebox.showerror(titolo, testo)

    def avviso(self, titolo: str, testo: str) -> None:
        messagebox.showinfo(titolo, testo)

    def conferma(self, titolo: str, testo: str) -> bool:
        return bool(messagebox.askyesno(titolo, testo))

    def chiedi_salva(self, titolo: str, nome_iniziale: str,
                     tipi: list[tuple[str, str]]) -> str:
        return filedialog.asksaveasfilename(
            title=titolo, initialfile=nome_iniziale, filetypes=tipi) or ""

    def chiedi_apri(self, titolo: str, tipi: list[tuple[str, str]]) -> str:
        return filedialog.askopenfilename(title=titolo, filetypes=tipi) or ""


def _apri_url_predefinito(url: str) -> bool:
    """Apre un URL nel browser di sistema; False se non riesce."""
    try:
        return bool(webbrowser.open(url))
    except Exception:
        return False


class FinestraDesktop(tk.Tk):
    """Finestra radice della GUI desktop."""

    def __init__(self, motore=None, apri_url=None, dialoghi=None):
        super().__init__()
        from .motore import Motore

        self._motore = motore if motore is not None else Motore()
        self._apri_url = apri_url if apri_url is not None else _apri_url_predefinito
        self._dialoghi = dialoghi if dialoghi is not None else Dialoghi()
        self._base: dict | None = None
        self._risultato = None
        self._stato = "pronto"
        self._inizio: float | None = None
        self._polling = False
        self._html_salvato: str | None = None
        self._html_temp: str | None = None
        self._avviso_avvio = ""

        self.title("N47Lens %s" % __version__)
        self.geometry("920x760")
        self.minsize(780, 620)
        self.configure(bg=SFONDO)
        self._configura_stile()
        self._costruisci()
        self.protocol("WM_DELETE_WINDOW", self.on_chiudi)
        self._applica_stato()
        self._aggiorna_stato_token()

    # ------------------------------------------------------------ stile

    def _configura_stile(self) -> None:
        stile = ttk.Style(self)
        try:
            stile.theme_use("clam")
        except tk.TclError:
            pass
        stile.configure("TFrame", background=SFONDO)
        stile.configure("Card.TFrame", background=SUPERFICIE)
        stile.configure("Titolo.TLabel", background=SFONDO, foreground=TESTO,
                        font=(_FONT, 15, "bold"))
        stile.configure("TLabel", background=SFONDO, foreground=TESTO,
                        font=(_FONT, 10))
        stile.configure("Card.TLabel", background=SUPERFICIE, foreground=TESTO,
                        font=(_FONT, 10))
        stile.configure("Muted.TLabel", background=SUPERFICIE, foreground=SECONDARIO,
                        font=(_FONT, 9))
        stile.configure("Link.TLabel", background=SUPERFICIE, foreground=ACCENTO_TESTO,
                        font=(_FONT, 9, "underline"), cursor="hand2")
        stile.configure("Stato.TLabel", background=SFONDO, foreground=SECONDARIO,
                        font=(_FONT, 9))
        stile.configure("Ok.TLabel", background=SFONDO, foreground=OK,
                        font=(_FONT, 9))
        stile.configure("Errore.TLabel", background=SFONDO, foreground=ERRORE,
                        font=(_FONT, 9))
        stile.configure("Card.TLabelframe", background=SUPERFICIE,
                        bordercolor=BORDO, relief="solid", borderwidth=1)
        stile.configure("Card.TLabelframe.Label", background=SUPERFICIE,
                        foreground=ACCENTO_TESTO, font=(_FONT, 10, "bold"))
        stile.configure("TButton", background="#f1ede4", foreground=TESTO,
                        bordercolor=BORDO, font=(_FONT, 10), padding=(10, 5))
        stile.map("TButton",
                  background=[("active", "#e9e3d6"), ("disabled", "#f4f1ea")],
                  foreground=[("disabled", "#9a948a")])
        stile.configure("Accent.TButton", background=ACCENTO, foreground="#101014",
                        bordercolor=ACCENTO, font=(_FONT, 10, "bold"),
                        padding=(18, 6))
        stile.map("Accent.TButton",
                  background=[("active", "#e0a520"), ("disabled", "#e6dfcf")],
                  foreground=[("disabled", "#8f8778")])
        stile.configure("TEntry", fieldbackground=SUPERFICIE, bordercolor=BORDO,
                        padding=4)
        stile.configure("TCombobox", fieldbackground=SUPERFICIE, padding=3)
        stile.configure("Card.TCheckbutton", background=SUPERFICIE,
                        foreground=TESTO, font=(_FONT, 10))

    def _area_testo(self, parent, altezza: int,
                    wrap: Literal["none", "char", "word"] = "none",
                    con_orizzontale: bool = False):
        """Area di testo con cornice e scrollbar; ritorna (cornice, tk.Text)."""
        cornice = tk.Frame(parent, bg=BORDO, padx=1, pady=1)
        interno = tk.Frame(cornice, bg=SUPERFICIE)
        interno.pack(fill="both", expand=True)
        testo = tk.Text(interno, height=altezza, wrap=wrap, font=(_MONO, 10),
                        bg=SUPERFICIE, fg=TESTO, insertbackground=TESTO,
                        relief="flat", highlightthickness=0, bd=0)
        verticale = ttk.Scrollbar(interno, orient="vertical", command=testo.yview)
        testo.configure(yscrollcommand=verticale.set)
        testo.grid(row=0, column=0, sticky="nsew", padx=(6, 0), pady=4)
        verticale.grid(row=0, column=1, sticky="ns")
        interno.rowconfigure(0, weight=1)
        interno.columnconfigure(0, weight=1)
        if con_orizzontale:
            orizzontale = ttk.Scrollbar(interno, orient="horizontal", command=testo.xview)
            testo.configure(xscrollcommand=orizzontale.set)
            orizzontale.grid(row=1, column=0, sticky="ew", padx=(6, 0))
        return cornice, testo

    # ------------------------------------------------------------ costruzione

    def _costruisci(self) -> None:
        principale = ttk.Frame(self, style="TFrame", padding=14)
        principale.pack(fill="both", expand=True)
        principale.columnconfigure(0, weight=1)
        principale.rowconfigure(2, weight=1)

        ttk.Label(principale, style="Titolo.TLabel",
                  text="N47Lens %s — monitor online dei tuoi progetti" % __version__
                  ).grid(row=0, column=0, sticky="w", pady=(0, 8))

        sez1 = ttk.LabelFrame(principale, text="1. Configurazione",
                              style="Card.TLabelframe", padding=10)
        sez1.grid(row=1, column=0, sticky="ew")
        sez1.columnconfigure(0, weight=1)
        campi = ttk.Frame(sez1, style="Card.TFrame")
        campi.grid(row=0, column=0, sticky="ew")
        campi.columnconfigure(0, weight=1)

        ttk.Label(campi, text="Proprietario GitHub:", style="Card.TLabel").grid(
            row=0, column=0, sticky="w")
        self.campo_owner = ttk.Entry(campi, font=(_FONT, 10))
        self.campo_owner.grid(row=1, column=0, sticky="ew", pady=(0, 6))

        ttk.Label(campi, text="Repository (uno per riga):", style="Card.TLabel").grid(
            row=2, column=0, sticky="w")
        cornice_repos, self.campo_repos = self._area_testo(campi, 3)
        cornice_repos.grid(row=3, column=0, sticky="ew", pady=(0, 6))

        ttk.Label(campi, text="Record Zenodo (facoltativo; uno per riga: id | etichetta)",
                  style="Card.TLabel").grid(row=4, column=0, sticky="w")
        cornice_zenodo, self.campo_zenodo = self._area_testo(campi, 3)
        cornice_zenodo.grid(row=5, column=0, sticky="ew", pady=(0, 6))

        riga_pypi = ttk.Frame(campi, style="Card.TFrame")
        riga_pypi.grid(row=6, column=0, sticky="ew", pady=(0, 6))
        riga_pypi.columnconfigure(1, weight=1)
        ttk.Label(riga_pypi, text="Pacchetto PyPI (facoltativo):",
                  style="Card.TLabel").grid(row=0, column=0, sticky="w")
        self.campo_pypi = ttk.Entry(riga_pypi, font=(_FONT, 10), width=28)
        self.campo_pypi.grid(row=0, column=1, sticky="ew", padx=(8, 16))
        ttk.Label(riga_pypi, text="Lingua del report:",
                  style="Card.TLabel").grid(row=0, column=2, sticky="w")
        self.combo_lingua = ttk.Combobox(
            riga_pypi, values=("Italiano", "English"), state="readonly", width=10)
        self.combo_lingua.grid(row=0, column=3, sticky="w", padx=(8, 0))
        self.combo_lingua.set("Italiano")

        riga_token = ttk.Frame(campi, style="Card.TFrame")
        riga_token.grid(row=7, column=0, sticky="ew", pady=(0, 4))
        riga_token.columnconfigure(1, weight=1)
        ttk.Label(riga_token, text="Token GitHub:", style="Card.TLabel").grid(
            row=0, column=0, sticky="w")
        self.campo_token = ttk.Entry(riga_token, show="•", font=(_FONT, 10))
        self.campo_token.grid(row=0, column=1, sticky="ew", padx=(8, 10))
        self.check_ricorda = ttk.Checkbutton(
            riga_token, text="Ricorda sul computer",
            style="Card.TCheckbutton")
        self.check_ricorda.grid(row=0, column=2, sticky="w")
        ttk.Label(riga_token, text="in chiaro; solo per l'utente del computer",
                  style="Muted.TLabel").grid(row=0, column=3, sticky="w", padx=(6, 0))

        riga_stato = ttk.Frame(campi, style="Card.TFrame")
        riga_stato.grid(row=8, column=0, sticky="ew", pady=(0, 6))
        self.etichetta_stato_token = ttk.Label(
            riga_stato, text="Token: assente", style="Muted.TLabel")
        self.etichetta_stato_token.grid(row=0, column=0, sticky="w")
        self.link_token = ttk.Label(riga_stato, text="Come creare il token?",
                                    style="Link.TLabel")
        self.link_token.grid(row=0, column=1, sticky="w", padx=(14, 0))
        self.link_token.bind("<Button-1>", lambda _e: self._apri_link_token())

        riga_pulsanti = ttk.Frame(campi, style="Card.TFrame")
        riga_pulsanti.grid(row=9, column=0, sticky="ew", pady=(2, 0))
        self.pulsante_analizza = ttk.Button(
            riga_pulsanti, text="Analizza", style="Accent.TButton",
            command=self.avvia_analisi)
        self.pulsante_analizza.pack(side="left")
        self.pulsante_salva_config = ttk.Button(
            riga_pulsanti, text="Salva configurazione…",
            command=self._salva_config_dialogo)
        self.pulsante_salva_config.pack(side="left", padx=(10, 0))
        self.pulsante_apri_config = ttk.Button(
            riga_pulsanti, text="Apri configurazione…",
            command=self._apri_config_dialogo)
        self.pulsante_apri_config.pack(side="left", padx=(10, 0))

        self.etichetta_avvisi = ttk.Label(
            campi, text="", style="Muted.TLabel", wraplength=840, justify="left")
        self.etichetta_avvisi.grid(row=10, column=0, sticky="w", pady=(8, 0))

        sez2 = ttk.LabelFrame(principale, text="2. Avanzamento e report",
                              style="Card.TLabelframe", padding=10)
        sez2.grid(row=2, column=0, sticky="nsew", pady=(10, 6))
        sez2.columnconfigure(0, weight=1)
        sez2.rowconfigure(1, weight=1)

        avanzamento = ttk.Frame(sez2, style="Card.TFrame")
        avanzamento.grid(row=0, column=0, sticky="ew", pady=(0, 6))
        self.barra = ttk.Progressbar(avanzamento, maximum=TOTALE_FASI, value=0,
                                     mode="determinate", length=340)
        self.barra.pack(side="left")
        self.etichetta_fase = ttk.Label(
            avanzamento, text="Pronto — 0 di %d fasi" % TOTALE_FASI,
            style="Card.TLabel")
        self.etichetta_fase.pack(side="left", padx=(12, 0))
        self.etichetta_tempo = ttk.Label(
            avanzamento, text="00:00", style="Muted.TLabel")
        self.etichetta_tempo.pack(side="right")

        cornice_report, self.testo_report = self._area_testo(
            sez2, 16, wrap="none", con_orizzontale=True)
        cornice_report.grid(row=1, column=0, sticky="nsew")
        self.testo_report.configure(state="disabled")

        riga_report = ttk.Frame(sez2, style="Card.TFrame")
        riga_report.grid(row=2, column=0, sticky="ew", pady=(8, 0))
        self.pulsante_salva_report = ttk.Button(
            riga_report, text="Salva report…", command=self._salva_report_dialogo)
        self.pulsante_salva_report.pack(side="left")
        self.pulsante_apri_html = ttk.Button(
            riga_report, text="Apri report HTML", command=self.apri_report_html)
        self.pulsante_apri_html.pack(side="left", padx=(10, 0))

        self.etichetta_stato = ttk.Label(
            principale, text="Pronto.", style="Stato.TLabel",
            wraplength=860, justify="left")
        self.etichetta_stato.grid(row=3, column=0, sticky="w")

    # ------------------------------------------------------------ form

    @staticmethod
    def _imposta_testo(widget, testo: str) -> None:
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", testo)
        widget.edit_reset()

    def _lingua_da_combo(self) -> str:
        return COMBO_LINGUE.get(self.combo_lingua.get(), "it")

    def _ricorda(self) -> bool:
        return bool(self.check_ricorda.instate(["selected"]))

    def leggi_form(self) -> FormConfig:
        """Legge i widget e costruisce il FormConfig (senza token)."""
        return FormConfig(
            owner=self.campo_owner.get().strip(),
            repos=modello.parse_repos(self.campo_repos.get("1.0", "end")),
            zenodo_records=modello.parse_zenodo(
                self.campo_zenodo.get("1.0", "end")),
            pypi_package=self.campo_pypi.get().strip(),
            lingua=self._lingua_da_combo(),
        )

    def carica_form(self, form: FormConfig, base: dict | None = None) -> None:
        """Popola i widget dal form; `base` e' il dict TOML caricato (conservato)."""
        self.campo_owner.delete(0, "end")
        self.campo_owner.insert(0, form.owner)
        self._imposta_testo(self.campo_repos, "\n".join(form.repos))
        righe_zenodo = []
        for rid, etichetta in form.zenodo_records:
            righe_zenodo.append("%s | %s" % (rid, etichetta) if etichetta
                                else str(rid))
        self._imposta_testo(self.campo_zenodo, "\n".join(righe_zenodo))
        self.campo_pypi.delete(0, "end")
        self.campo_pypi.insert(0, form.pypi_package)
        lingua = form.lingua if form.lingua in LINGUA_COMBO else "it"
        self.combo_lingua.set(LINGUA_COMBO[lingua])
        self._base = copy.deepcopy(base) if isinstance(base, dict) else None
        self._aggiorna_avvisi()
        self._aggiorna_stato_token()

    def imposta_avviso(self, testo: str) -> None:
        """Imposta l'avviso di avvio mostrato nell'area informativa."""
        self._avviso_avvio = str(testo or "")
        self._aggiorna_avvisi()

    def _aggiorna_avvisi(self) -> None:
        avvisi: list[str] = []
        if self._avviso_avvio:
            avvisi.append(self._avviso_avvio)
        base = self._base
        if isinstance(base, dict):
            avanzate: list[str] = []
            openalex = base.get("openalex")
            if isinstance(openalex, dict) and (openalex.get("mailto")
                                               or openalex.get("orcid")):
                avanzate.append("openalex")
            submissions = base.get("submissions")
            if isinstance(submissions, dict) and submissions.get("cases"):
                avanzate.append("submissions (%d casi)" % len(submissions["cases"]))
            mentions = base.get("mentions")
            if isinstance(mentions, dict) and mentions.get("terms"):
                avanzate.append("mentions (%d termini)" % len(mentions["terms"]))
            archive = base.get("archive")
            if isinstance(archive, dict) and archive.get("queries"):
                avanzate.append("archive (%d query)" % len(archive["queries"]))
            report = base.get("report")
            if isinstance(report, dict) and report.get("output"):
                avanzate.append("report.output")
            if avanzate:
                avvisi.append("Sezioni avanzate conservate dal file aperto: "
                              + ", ".join(avanzate) + ".")
        self.etichetta_avvisi.configure(text="\n".join(avvisi))

    def _aggiorna_stato_token(self) -> None:
        env = credenziali.leggi_env()
        if env.get("GITHUB_TOKEN"):
            self.etichetta_stato_token.configure(
                text="Token: presente nel file", style="Ok.TLabel")
        else:
            self.etichetta_stato_token.configure(
                text="Token: assente", style="Muted.TLabel")

    # ------------------------------------------------------------ stati

    def _applica_stato(self) -> None:
        in_corso = self._stato == "in_corso"
        stato_campi = "disabled" if in_corso else "normal"
        for widget in (self.campo_owner, self.campo_pypi, self.campo_token):
            widget.configure(state=stato_campi)
        for area in (self.campo_repos, self.campo_zenodo):
            area.configure(state=stato_campi)
        self.check_ricorda.configure(state=stato_campi)
        self.combo_lingua.configure(state="disabled" if in_corso else "readonly")
        self.pulsante_analizza.configure(state=stato_campi)
        self.pulsante_salva_config.configure(state=stato_campi)
        self.pulsante_apri_config.configure(state=stato_campi)
        report_pronto = (self._stato == "completato"
                         and self._risultato is not None)
        stato_report = "normal" if report_pronto else "disabled"
        self.pulsante_salva_report.configure(state=stato_report)
        self.pulsante_apri_html.configure(state=stato_report)

    def _mostra_errore(self, messaggio: str) -> None:
        self.etichetta_stato.configure(text=messaggio, style="Errore.TLabel")
        self._dialoghi.errore("N47Lens", messaggio)

    def _focus_primo_errore(self, form: FormConfig) -> None:
        if not form.owner.strip():
            self.campo_owner.focus_set()
        elif not form.repos or any("/" in repo for repo in form.repos):
            self.campo_repos.focus_set()
        else:
            self.campo_pypi.focus_set()

    # ------------------------------------------------------------ cronometro

    def _mmss(self, secondi: float) -> str:
        totale = int(secondi)
        return "%02d:%02d" % (totale // 60, totale % 60)

    def _trascorso(self) -> float:
        if self._inizio is None:
            return 0.0
        return max(0.0, time.monotonic() - self._inizio)

    def _aggiorna_cronometro(self) -> None:
        if self._inizio is not None:
            self.etichetta_tempo.configure(text=self._mmss(self._trascorso()))

    # ------------------------------------------------------------ analisi

    def avvia_analisi(self) -> None:
        """Valida il form, salva il TOML automatico, risolve il token e avvia il run."""
        if self._stato == "in_corso" or self._motore.in_corso():
            self._mostra_errore("Un'analisi è già in corso.")
            return
        form = self.leggi_form()
        errori = form.errori()
        if errori:
            self._mostra_errore("Controlla la configurazione:\n- "
                                + "\n- ".join(errori))
            self._focus_primo_errore(form)
            return
        config_dict = form.a_dict(self._base)
        diagnostica = config.valida(config_dict)
        if diagnostica.errori:
            self._mostra_errore("Configurazione non valida: "
                                + "; ".join(diagnostica.errori))
            return
        try:
            modello.scrivi_atomico(modello.percorso_config(),
                                   modello.toml_da_form(form, self._base))
        except (OSError, TypeError) as exc:
            self._mostra_errore(
                "Impossibile salvare la configurazione automatica: %s" % exc)
            return
        token = self.campo_token.get().strip()
        if token and self._ricorda():
            try:
                credenziali.scrivi_token(token)
            except OSError as exc:
                self._mostra_errore("Impossibile salvare il token: %s" % exc)
                return
        env = credenziali.leggi_env(token or None)
        if not env.get("GITHUB_TOKEN"):
            self._mostra_errore(
                "Serve un token GitHub in sola lettura: incollalo nel campo Token GitHub.")
            self.campo_token.focus_set()
            return
        if not self._motore.avvia(config_dict, env):
            self._mostra_errore("Un'analisi è già in corso.")
            return
        self._risultato = None
        self._html_salvato = None
        self._inizio = time.monotonic()
        self._stato = "in_corso"
        self.barra["value"] = 0
        self.etichetta_fase.configure(text="Analisi in corso…")
        self.etichetta_tempo.configure(text="00:00")
        self.etichetta_stato.configure(
            text="Analisi in corso: può richiedere alcuni minuti.",
            style="Stato.TLabel")
        self._imposta_testo(self.testo_report, "")
        self.testo_report.configure(state="disabled")
        self._applica_stato()
        self._aggiorna_stato_token()
        self._schedula_polling()

    def _schedula_polling(self, attesa_ms: int = 100) -> None:
        if self._polling:
            return
        self._polling = True
        self.after(max(10, int(attesa_ms)), self.pompa_eventi)

    def pompa_eventi(self, attesa_ms: int = 100) -> None:
        """Legge gli eventi del motore senza bloccare e aggiorna i widget (main thread)."""
        self._polling = False
        try:
            self.update()
        except tk.TclError:
            return
        while True:
            try:
                evento = self._motore.eventi.get_nowait()
            except queue.Empty:
                break
            self._gestisci_evento(evento)
        if self._stato == "in_corso":
            self._aggiorna_cronometro()
            self._schedula_polling(attesa_ms)

    def _gestisci_evento(self, evento: tuple) -> None:
        tipo = evento[0]
        if tipo == "fase":
            _tipo, nome, indice, totale = evento
            self.barra["value"] = indice
            etichetta = FASI.get(nome, nome)
            self.etichetta_fase.configure(
                text="Fase %d di %d — %s · %s" % (indice, totale, nome, etichetta))
            self._aggiorna_cronometro()
        elif tipo == "fatto":
            self._completa(evento[1])
        elif tipo == "errore":
            self._fallisci(str(evento[1]))

    def _completa(self, risultato) -> None:
        self._risultato = risultato
        self.barra["value"] = TOTALE_FASI
        self._aggiorna_cronometro()
        self.etichetta_fase.configure(text="Completato — 11 di 11 fasi")
        self._imposta_testo(self.testo_report, risultato.testo)
        self.testo_report.configure(state="disabled")
        self._stato = "completato"
        self._applica_stato()
        self.etichetta_stato.configure(
            text="Analisi completata in %s." % self._mmss(self._trascorso()),
            style="Ok.TLabel")

    def _fallisci(self, messaggio: str) -> None:
        self._stato = "pronto"
        self.etichetta_fase.configure(text="Errore — nessun report")
        self._applica_stato()
        self._mostra_errore(messaggio)

    # ------------------------------------------------------------ salva/apri

    def salva_report(self, path) -> str | None:
        """Scrive il report testo in `path` e l'HTML omonimo (`.html`) accanto."""
        if self._risultato is None:
            self._mostra_errore("Nessun report da salvare: esegui prima «Analizza».")
            return None
        percorso = Path(str(path))
        percorso.parent.mkdir(parents=True, exist_ok=True)
        percorso.write_text(self._risultato.testo, encoding="utf-8")
        percorso_html = None
        if self._risultato.html:
            html_path = percorso.with_suffix(".html")
            html_path.write_text(self._risultato.html, encoding="utf-8")
            percorso_html = str(html_path)
            self._html_salvato = percorso_html
        elenco = str(percorso)
        if percorso_html:
            elenco += " e " + percorso_html
        self.etichetta_stato.configure(
            text="Report salvato: %s. Il report contiene dati pubblici: "
                 "rileggilo prima di condividerlo." % elenco,
            style="Ok.TLabel")
        return str(percorso)

    def _salva_report_dialogo(self) -> None:
        if self._risultato is None:
            self._mostra_errore("Nessun report da salvare: esegui prima «Analizza».")
            return
        percorso = self._dialoghi.chiedi_salva(
            "Salva report", "n47lens-report.txt",
            [("Report testo", "*.txt"), ("Tutti i file", "*.*")])
        if not percorso:
            return
        try:
            self.salva_report(percorso)
        except OSError as exc:
            self._mostra_errore("Impossibile salvare il report: %s" % exc)

    def apri_report_html(self) -> str:
        """Apre l'HTML salvato in sessione oppure un temporaneo nel browser di sistema."""
        if self._risultato is None or not self._risultato.html:
            self._mostra_errore(
                "Nessun report HTML disponibile: esegui prima «Analizza».")
            return ""
        if self._html_salvato and Path(self._html_salvato).exists():
            destinazione = Path(self._html_salvato)
        else:
            destinazione = Path(tempfile.gettempdir()) / "n47lens-report.html"
            try:
                destinazione.write_text(self._risultato.html, encoding="utf-8")
            except OSError as exc:
                self._mostra_errore(
                    "Impossibile scrivere il report HTML temporaneo: %s" % exc)
                return ""
            self._html_temp = str(destinazione)
        uri = destinazione.as_uri()
        aperto = False
        try:
            aperto = bool(self._apri_url(uri))
        except Exception:
            aperto = False
        if not aperto:
            self.etichetta_stato.configure(
                text="Report HTML pronto: %s" % destinazione, style="Stato.TLabel")
        return str(destinazione)

    def salva_configurazione(self, path) -> bool:
        """Scrive il TOML del form (con `base` conservato) in `path`."""
        form = self.leggi_form()
        diagnostica = config.valida(form.a_dict(self._base))
        if diagnostica.errori:
            self._mostra_errore("Configurazione non valida: "
                                + "; ".join(diagnostica.errori))
            return False
        try:
            modello.scrivi_atomico(path, modello.toml_da_form(form, self._base))
        except (OSError, TypeError) as exc:
            self._mostra_errore("Impossibile salvare la configurazione: %s" % exc)
            return False
        self.etichetta_stato.configure(
            text="Configurazione salvata: %s" % path, style="Ok.TLabel")
        return True

    def _salva_config_dialogo(self) -> None:
        percorso = self._dialoghi.chiedi_salva(
            "Salva configurazione", "n47lens.toml",
            [("Configurazione TOML", "*.toml"), ("Tutti i file", "*.*")])
        if percorso:
            self.salva_configurazione(percorso)

    def apri_configurazione(self, path) -> bool:
        """Legge un TOML, rifiuta forme non rappresentabili e popola il form."""
        try:
            data = modello.apri_file(path)
        except config.ConfigError as exc:
            self._mostra_errore(str(exc))
            return False
        ok, motivo = modello.rappresentabile(data)
        if not ok:
            self._mostra_errore(motivo)
            return False
        self.carica_form(FormConfig.da_dict(data), base=data)
        self.etichetta_stato.configure(
            text="Configurazione caricata: %s" % path, style="Ok.TLabel")
        return True

    def _apri_config_dialogo(self) -> None:
        percorso = self._dialoghi.chiedi_apri(
            "Apri configurazione",
            [("Configurazione TOML", "*.toml"), ("Tutti i file", "*.*")])
        if percorso:
            self.apri_configurazione(percorso)

    def _apri_link_token(self) -> None:
        try:
            self._apri_url(URL_TOKEN)
        except Exception:
            pass

    # ------------------------------------------------------------ chiusura

    def _pulisci_temp(self) -> None:
        if self._html_temp and self._html_temp != self._html_salvato:
            try:
                Path(self._html_temp).unlink(missing_ok=True)
            except OSError:
                pass
        self._html_temp = None

    def on_chiudi(self) -> None:
        """Conferma se un run e' in corso, ripulisce il temporaneo e chiude."""
        if self._stato == "in_corso" or self._motore.in_corso():
            if not self._dialoghi.conferma(
                    "Analisi in corso",
                    "Un'analisi è in corso. Chiudere comunque la finestra?"):
                return
        self._pulisci_temp()
        try:
            self.destroy()
        except tk.TclError:
            pass
