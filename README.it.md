# N47Lens

[![CI](https://github.com/Strugiss/N47Lens/actions/workflows/ci.yml/badge.svg)](https://github.com/Strugiss/N47Lens/actions/workflows/ci.yml)
[![Docs](https://github.com/Strugiss/N47Lens/actions/workflows/docs.yml/badge.svg)](https://strugiss.github.io/N47Lens/)
[![PyPI](https://img.shields.io/pypi/v/n47lens)](https://pypi.org/project/n47lens/)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24845728.svg)](https://doi.org/10.5281/zenodo.24845728)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/)

N47Lens monitora la **presenza online dei risultati di ricerca** su GitHub, Zenodo, PyPI e OpenAlex e produce un report in sola lettura, in testo e HTML. Non modifica le risorse remote e non stampa mai i token.

## Cosa legge

- **GitHub API** — repository, release e download, issue/PR, CI/actions, traffico, notifiche.
- **Zenodo** — record pubblici (views e download).
- **PyPI** — versione del pacchetto e download (via pypistats).
- **OpenAlex** — autore per ORCID e citazioni dei DOI Zenodo.
- **Hacker News, Ecosyste.ms, Internet Archive** — menzioni e risultati d'archivio opzionali.

## Requisiti

- Python >= 3.11
- Un token GitHub in sola lettura (necessario per la sezione GitHub)
- `GH_NOTIF_TOKEN` opzionale per le notifiche

## Installazione

```bash
pip install n47lens
# oppure dai sorgenti
git clone https://github.com/Strugiss/N47Lens.git
cd N47Lens
pip install -e ".[dev]"
```

## Avvio rapido

```bash
cp n47lens.example.toml n47lens.toml
# modifica n47lens.toml con owner, repo, record Zenodo e pacchetto
export GITHUB_TOKEN=...
n47lens --config n47lens.toml --output report.txt
```

Il report HTML viene scritto accanto al report testuale (`report.html`), salvo `--no-html`.

## Configurazione

Il file TOML ha queste sezioni:

| Sezione | Chiavi |
|---|---|
| `[report]` | `title`, `language` (`en`/`it`), `output` |
| `[github]` | `owner`, `repos` (oppure `[[github.owners]]`) |
| `[zenodo]` | `records` (`id`, `label`); `[]` = nessuno |
| `[pypi]` | `package` oppure `packages`; `packages = []` = niente PyPI |
| `[openalex]` | `mailto`, `orcid`; `orcid` vuoto salta l'autore |
| `[submissions]` | `cases` (`name`, `org`, `repo`, `number`, `since`) |
| `[mentions]` | `terms` |
| `[archive]` | `queries` (`label`, `query`) |

Tutte le sezioni facoltative possono essere vuote: una configurazione minima
col solo GitHub (`owner`, `repos`, `[pypi] packages = []`, record/termini/query
vuoti) è valida.

Vedi [`n47lens.example.toml`](n47lens.example.toml) per un esempio completo.

## CLI

| Opzione | Descrizione |
|---|---|
| `--config PATH` | File di configurazione TOML |
| `--output`, `-o` | Percorso del report testuale |
| `--html PATH` | Percorso del report HTML |
| `--no-html` | Non scrivere il report HTML |
| `--version` | Mostra la versione |
| `--help` | Mostra l'aiuto |

Il report è in **inglese di default**; imposta `[report] language = "it"` per l'italiano.

## GUI locale

```bash
n47lens gui --config n47lens.toml
```

Apre `http://127.0.0.1:8765/` (solo loopback): wizard del token, editor TOML,
avanzamento della raccolta, anteprima e download del report. Il token resta nel
processo o in `~/.config/n47lens/.env`; non viene mai restituito al browser.

## GUI desktop e pacchetti portable (0.3.0)

```bash
n47lens desktop          # oppure, dopo pip install: n47lens-desktop
```

Apre una sola finestra **tkinter/ttk** in italiano pensata per utenti
inesperti:

- configurazione guidata: proprietario GitHub e repository, record Zenodo
  facoltativi (`id | etichetta` per riga) e pacchetto PyPI facoltativo, token
  GitHub mascherato con il collegamento "Come creare il token?", lingua del
  report precompilata su **Italiano** (`English` selezionabile; il default
  globale resta `en` per CLI e GUI web);
- pulsante **Analizza**: barra di avanzamento con le 11 fasi, cronometro e
  report testuale in sola lettura; **Salva report…** scrive `.txt` e `.html`;
  **Apri report HTML** apre l'HTML salvato o una copia temporanea nel browser
  di sistema;
- **Apri/Salva configurazione…**: round-trip TOML conservativo (le sezioni
  avanzate sono conservate; i file multi-proprietario/multi-pacchetto sono
  rifiutati con un messaggio: per quelli restano CLI e GUI web).

La configurazione è salvata in `~/.config/n47lens/n47lens.toml` (mai il token)
e ricaricata all'avvio; `--config PATH` forza un file. Il token resta in
memoria salvo "Ricorda sul computer": in tal caso viene scritto in chiaro in
`~/.config/n47lens/.env` (0600 su POSIX). Nessun GitHub Device Flow OAuth in
0.3.0 (rinviato alla 0.4.0).

La finestra usa tkinter della stdlib Python (su Linux installa `python3-tk`
se manca). **Pacchetti portable senza Python**: estrai
`N47Lens-0.3.0-Windows-x86_64.zip` e fai doppio click su `N47Lens.exe`,
oppure estrai `N47Lens-0.3.0-Linux-x86_64.tar.gz` e avvia `./n47lens.sh`.
I sorgenti di build (spec PyInstaller onedir, entry point, script, `LEGGIMI.txt`)
vivono in `Packaging/`; artefatti e `.sha256` in `Release/`.

## Output

Il report testuale contiene le sezioni GitHub, Zenodo, PyPI, OpenAlex e menzioni, più il riepilogo "RICHIEDE AZIONE?". Il report HTML è una pagina autonoma con CSS inline e nessuna richiesta esterna.

## Privacy

- I token si leggono da variabili d'ambiente o da un `.env` locale; non vengono mai stampati.
- Il report contiene dati pubblici, ma va riletto prima di condividerlo: può includere nomi di repository e link a submission.
- N47Lens è in sola lettura su ogni servizio remoto.

## Sviluppo

```bash
pip install -e ".[dev]"
pytest
ruff check Script/n47lens Test
mypy Script/n47lens
```

La suite usa client finti e zero rete.

## Licenza

MIT — vedi [LICENSE](LICENSE).

## Citazione

Se usi N47Lens nella ricerca, cita l'archivio Zenodo:

- DOI di versione: [10.5281/zenodo.24845728](https://doi.org/10.5281/zenodo.24845728)
- Concept DOI (tutte le versioni): [10.5281/zenodo.24845727](https://doi.org/10.5281/zenodo.24845727)

La citazione machine-readable è in [CITATION.cff](CITATION.cff).

## Archivio

- Software Heritage: `swh:1:snp:88494981f12250ce51b6e3b0293d626dd279c888`
