# Configuration

N47Lens reads a TOML file passed with `--config`. Start from
`n47lens.example.toml`.

## Sections

| Section | Keys | Meaning |
|---|---|---|
| `[report]` | `title`, `language`, `output` | Report title and default text output. `language` defaults to `en`; `it` is selectable. |
| `[github]` | `owner`, `repos` **or** `[[github.owners]]` | One owner with many repos (0.1.0 form) or multiple owners (0.2.0 form). The two forms are alternatives. |
| `[zenodo]` | `records` (`id`, `label`) | Zenodo record IDs to monitor. |
| `[pypi]` | `package` **or** `packages` | One package (0.1.0 form) or a list of packages (0.2.0 form). The two forms are alternatives. |
| `[openalex]` | `mailto`, `orcid` | OpenAlex polite-pool email and author ORCID. |
| `[submissions]` | `cases` (`name`, `org`, `repo`, `number`, `since`) | JOSS/pyOpenSci submission issues and the date after which new comments are reported. |
| `[mentions]` | `terms` | Terms searched in Hacker News and GitHub mentions. |
| `[archive]` | `queries` (`label`, `query`) | Internet Archive queries. |

## Example

```toml
[report]
title = "N47Lens"
language = "en"
output = "n47lens-report.txt"

[github]
owner = "your-github-username"
repos = ["your-repo"]

# 0.2.0 alternative to the two lines above:
# [[github.owners]]
# owner = "second-org"
# repos = ["repo-a", "repo-b"]

[zenodo]
records = [{ id = "00000000", label = "your Zenodo record" }]

[pypi]
package = "your-package"

# 0.2.0 alternative:
# packages = ["package-a", "package-b"]

[openalex]
mailto = "you@example.org"
orcid = "0000-0000-0000-0000"
```

## Validation

Invalid TOML, a missing file or an unsupported `language` value stops the run
with exit code 2 and a clear `ERRORE:` message. The report is not written.
