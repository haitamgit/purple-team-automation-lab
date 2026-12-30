
from base import *
from datetime import datetime, timezone
from contextlib import closing
import sqlite3

SCENARIOS = {
    'auth': ('Échecs répétés', 'Windows', 'T1110', 'auth.failure', 5),
    'priv': ('Ajout à un groupe privilégié', 'Linux', 'T1098', 'group.admin.add', 1),
    'account': ('Création de compte administratif', 'Windows', 'T1136.001', 'account.admin.create', 1),
    'process': ('Processus inhabituel', 'Linux', 'Signal contextuel', 'process.unusual', 1),
    'config': ('Modification de la journalisation', 'Windows', 'T1562.002', 'logging.disabled', 1),
}
DB = Path(os.environ.get('LAB_DB', Path(__file__).with_name('runs.sqlite3')))

def events(key):
    _, platform, _, event, count = SCENARIOS[key]
    return [dict(platform=platform, event=event, sequence=i+1, synthetic=True) for i in range(count)]

def detect(key, batch, profile):
    _, platform, _, event, threshold = SCENARIOS[key]
    if profile == 'baseline':
        threshold = 8 if key == 'auth' else threshold
        if key == 'config':
            return False
    return sum(row['event'] == event and row['platform'] == platform for row in batch) >= threshold

def runs(selection=None):
    with closing(sqlite3.connect(DB)) as db, db:
        db.row_factory = sqlite3.Row
        db.execute("""CREATE TABLE IF NOT EXISTS runs
                   (id INTEGER PRIMARY KEY, ts TEXT, scenario TEXT, profile TEXT, detected INTEGER)""")
        if selection:
            keys = SCENARIOS if selection == 'all' else [selection]
            now = datetime.now(timezone.utc).isoformat(timespec='seconds')
            db.executemany("INSERT INTO runs (ts,scenario,profile,detected) VALUES (?,?,?,?)",
                           [(now, key, profile, detect(key, events(key), profile))
                            for key in keys for profile in ('baseline', 'improved')])
        return [dict(row) for row in db.execute("SELECT * FROM runs ORDER BY id DESC LIMIT 200")]

def view(path, params, post):
    if path == '/run' and post and params.get('scenario') in (*SCENARIOS, 'all'):
        history = runs(params['scenario'])
        feedback = '<p role="status">Exécution synthétique enregistrée.</p>'
    elif path in ('/', '/export.json', '/export.csv') and not post:
        history = runs()
        feedback = ''
    else:
        return 404, 'text/plain', 'Route introuvable.'
    if path.startswith('/export'):
        return (200, *export(history, path.split('.')[-1]))
    comparison = [(name, sum(detect(key, events(key), 'baseline') for key in SCENARIOS),
                   sum(detect(key, events(key), 'improved') for key in SCENARIOS))
                  for name in ['Scénarios positifs détectés sur 5']]
    options = '<option value="all">Tous les scénarios</option>' + ''.join(
        f'<option value="{key}">{escape(value[0])}</option>' for key, value in SCENARIOS.items())
    catalog = table(['Scénario','Source simulée','ATT&CK ou contexte','Signal'],
                    [value[:4] for value in SCENARIOS.values()])
    rows = [(r['ts'], SCENARIOS[r['scenario']][0], r['profile'], 'Détecté' if r['detected'] else 'Manqué')
            for r in history]
    content = f"""<section><h2>Validation des règles</h2>{feedback}
<form method="post" action="/run"><label>Scénario <select name="scenario">{options}</select></label>
<button>Lancer la comparaison</button></form></section>
<section><h2>Couverture sur le jeu synthétique</h2>{table(['Indicateur','Initial','Amélioré'],comparison)}</section>
<section><h2>Catalogue</h2>{catalog}</section><section><h2>Historique · 200 derniers résultats</h2>
<p class="actions"><a href="/export.csv">CSV</a><a href="/export.json">JSON</a></p>
{table(['Date UTC','Scénario','Règles','Résultat'],rows) if rows else '<p>Aucune exécution enregistrée.</p>'}</section>"""
    return 200, 'text/html', page('Purple Team Automation Lab', 'Validation locale sur journaux Windows et Linux synthétiques', content)

route(view, 8101)

