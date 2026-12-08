# Output

N47Lens writes two files:

- a **text report** (`--output`, default `n47lens-report.txt`);
- an **HTML report** (`--html`, default next to the text report).

Use `--no-html` to skip the HTML file. The HTML page uses inline CSS, system
fonts and no external requests (no Google Fonts, no `<script>`, no `<img>`), so
it can be opened offline.

## Language

The report language defaults to **English**. Set `[report] language = "it"` in
the TOML configuration for the Italian report; `"en"` is the other accepted
value. The choice applies to both the text and the HTML report, and the HTML
`<html lang="...">` attribute follows it.

## Sections

The report contains:

- GitHub: repositories, stars/forks, releases/downloads, issues/PRs, CI runs,
  traffic and notifications;
- Zenodo: views and downloads per record;
- PyPI: current version, recent and total downloads;
- OpenAlex: author and citations;
- mentions: Hacker News, Ecosyste.ms, Internet Archive;
- an **ACTION REQUIRED?** summary (`RICHIEDE AZIONE?` in the Italian report)
  with the items that need attention.

## Privacy

The report contains public data, but it may include repository names and
submission links. Review it before sharing. Tokens are never included.
