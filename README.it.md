# N47Lens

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
| `[github]` | `owner`, `repos` |
| `[zenodo]` | `records` (`id`, `label`) |
| `[pypi]` | `package` |
| `[openalex]` | `mailto`, `orcid` |
| `[submissions]` | `cases` (`name`, `org`, `repo`, `number`, `since`) |
| `[mentions]` | `terms` |
| `[archive]` | `queries` (`label`, `query`) |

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

Il report è attualmente in italiano; l'output inglese è previsto per la 0.2.0.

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
