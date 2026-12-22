# Runs a refresh plan's SQL files on the PC through the Cure MCP server's own ODBC connection code
# (no MCP round-trips). Output per call: <out>/<job>_<br>.json = {"result": <markdown table as cure_run_query returns>}
# usage: <cure venv python> run_plan_win.py <plan dir with plan.json + sql/> <out dir> [jobs...]
import sys, os, json, time, traceback, concurrent.futures as cf
sys.path.insert(0, r'C:\Cure_MCP'); os.chdir(r'C:\Cure_MCP')
import cure_mcp_server as S
pd, out = sys.argv[1], sys.argv[2]; only = set(sys.argv[3:])
os.makedirs(out, exist_ok=True)
P = json.load(open(os.path.join(pd, 'plan.json'), encoding='utf-8'))
log = open(os.path.join(out, '_log.txt'), 'a', encoding='utf-8')
def one(it):
    f = os.path.join(out, f"{it['job']}_{it['br']}.json")
    if os.path.exists(f): return it['job'], it['br'], 'skip'
    sql = open(os.path.join(pd, 'sql', os.path.basename(it['sql'].replace('\\', '/'))), encoding='utf-8').read()
    t = time.time()
    for k in range(3):
        try:
            rows = S._execute(sql, 'ALL', 20000) if it['branch'] == 'ALL' else S._query_branch(it['branch'], sql, 20000)
            bad = [r for r in rows if r.get('_error')]
            if bad: raise RuntimeError(str(bad)[:300])
            json.dump({'result': S._result(rows, it.get('fmt', 'markdown'))}, open(f + '.tmp', 'w', encoding='utf-8'), ensure_ascii=False)
            os.replace(f + '.tmp', f); return it['job'], it['br'], f'{len(rows)} rows {time.time()-t:.0f}s'
        except Exception as e:
            err = repr(e)[:300]; time.sleep(20)
    return it['job'], it['br'], 'ERROR ' + err
items = [i for i in P['items'] if not only or i['job'] in only]
with cf.ThreadPoolExecutor(4) as ex:
    for r in ex.map(one, items):
        log.write('\t'.join(r) + '\n'); log.flush(); print(*r, flush=True)
log.write('DONE\n'); log.close()
