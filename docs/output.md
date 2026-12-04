# Output

N47Lens writes two files:

- a **text report** (`--output`, default `n47lens-report.txt`);
- an **HTML report** (`--html`, default next to the text report).

Use `--no-html` to skip the HTML file. The HTML page uses inline CSS and no
external requests, so it can be opened offline.

## Sections

The report contains:

- GitHub: repositories, stars/forks, releases/downloads, issues/PRs, CI runs,
  traffic and notifications;
- Zenodo: views and downloads per record;
- PyPI: current version, recent and total downloads;
- OpenAlex: author and citations;
- mentions: Hacker News, Ecosyste.ms, Internet Archive;
- a **RICHIEDE AZIONE?** summary with the items that need attention.

## Privacy

The report contains public data, but it may include repository names and
submission links. Review it before sharing. Tokens are never included.
