# -*- coding: utf-8 -*-
"""Regressione: commento con emoji (👋) nel report, senza UnicodeEncodeError.

Difetto origine: su console Windows cp1252, `report.sezione_b` -> `Writer.p` ->
`print` sollevava `UnicodeEncodeError` su `\\U0001f44b` (👋) nei commenti JOSS.
Il monolite Archivio\\PublishMonitor_v3_20260916.py non crashava perche' riconfigurava sys.stdout
in utf-8 con errors="replace" (righe 17-20); dalla 0.2.0 quel blocco vive in
`cli.main` (C10) e il test lo applica esplicitamente con `cli._reconfigura_stdout()`.

Il render qui sotto stampa su stdout REALE (niente redirect: StringIO non
riprodurrebbe il difetto) e verifica che la riga con 👋 compaia nel file utf-8.

Solo stdlib: eseguibile con `python test_report_emoji.py` o `python -m pytest`.
"""

import os
import sys
import tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(os.path.dirname(QUI), "Script")
if SCRIPT not in sys.path:
    sys.path.insert(0, SCRIPT)

from n47lens import cli, report
from n47lens.github_api import Esito, SottomissioneVista

COMMENTO_EMOJI = "Grazie per il riscontro 👋 a presto!"


def _data_con_emoji():
    vista = SottomissioneVista(Esito(200, {}))
    vista.titolo = "Submission #338"
    vista.stato = "open"
    vista.label = ["0/pre-review-checks"]
    vista.creato = "2026-08-10T00:00:00Z"
    vista.aggiornato = "2026-09-16T00:00:00Z"
    vista.commenti = 1
    vista.esito_commenti = Esito(200, [{"created_at": "2026-09-16T10:00:00Z",
                                        "user": {"login": "Strugiss"},
                                        "body": COMMENTO_EMOJI}])
    vista.commenti_letti = 1
    vista.ultimi = [("2026-09-16T10:00:00Z", "Strugiss", COMMENTO_EMOJI, False)]
    vista.soglia_dt = "2026-09-01T00:00:00+00:00"
    vista.nuovi = 1
    caso = report.SottomissioneCasoVista("pyOpenSci", "pyOpenSci", "software-submission",
                                         338, "2026-09-01", vista)
    return report.ReportData(repos=[], sottomissioni=[caso], menzioni=[])


def test_render_emoji_senza_crash():
    """render su Writer temporaneo: nessuna eccezione e 👋 presente nel file."""
    cli._reconfigura_stdout()
    data = _data_con_emoji()
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "report.txt")
        writer = report.Writer(path)
        try:
            report.render(data, writer, lingua="it")
        finally:
            writer.close()
        with open(path, "r", encoding="utf-8") as f:
            testo = f.read()
    assert "B) SOTTOMISSIONI" in testo, "sezione B assente dal report"
    assert COMMENTO_EMOJI in testo, "riga del commento con 👋 assente dal file"


def main():
    test_render_emoji_senza_crash()
    print("PASS: 1/1 test report emoji (B/Writer/p su console cp1252)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
