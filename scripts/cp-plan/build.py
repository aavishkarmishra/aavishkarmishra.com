import json, re, os, pathlib, datetime as dt, calendar
os.chdir(pathlib.Path(__file__).resolve().parent)
from urllib.parse import quote
from curriculum import WEEKS, CS
from roadmap import STAGES, RULES
import interview as IV
from cses_tech import T as CSES_TECH
from collections import Counter

START = dt.date(2026, 9, 28)
NAME = {i: t for s in CS for i, t in s['tasks']}

# ---- Codeforces picks: unsolved, not special, most-solved first, never reused ----
P = json.load(open('probs.json'))['result']
stats = {(s['contestId'], s['index']): s['solvedCount'] for s in P['problemStatistics']}
tried = {(s['problem'].get('contestId'), s['problem']['index']) for s in json.load(open('status.json'))['result']}
used = set()
def cf_pick(lo, hi, tags, min_cid=1700):
    c = [p for p in P['problems'] if p.get('rating') and lo <= p['rating'] <= hi and p['contestId'] >= min_cid
         and (p['contestId'], p['index']) not in tried and (p['contestId'], p['index']) not in used
         and '*special' not in p['tags'] and (not tags or set(tags) & set(p['tags']))]
    c.sort(key=lambda p: -stats.get((p['contestId'], p['index']), 0))
    p = c[0]; used.add((p['contestId'], p['index']))
    return {'k': f"cf{p['contestId']}{p['index']}", 't': f"CF {p['contestId']}{p['index']} · {p['name']}", 'r': p['rating'],
            'u': f"https://codeforces.com/problemset/problem/{p['contestId']}/{p['index']}"}
def furl(tags, lo, hi): return 'https://codeforces.com/problemset?order=BY_SOLVED_DESC&tags=' + quote(','.join(tags + [f'{lo}-{hi}']))

# ---- AtCoder picks: ABC 200+, by difficulty band, newest first ----
AP = json.load(open('ac_problems.json')); AM = json.load(open('ac_models.json'))
apool = sorted([(p['contest_id'], p['id'], p['name'], AM[p['id']]['difficulty']) for p in AP
                if p['contest_id'].startswith('abc') and int(p['contest_id'][3:]) >= 100 and p['id'] in AM and AM[p['id']].get('difficulty') is not None
                and p['problem_index'] in 'CDEF'], reverse=True)
aused = set()
def ac_pick(lo, hi):
    # widen the band when a level runs dry; the pool of ABC C–F is small
    for pad in range(0, 1200, 200):
        for cid, pid, name, d in apool:
            if lo - pad <= d <= hi + pad and pid not in aused:
                aused.add(pid)
                return {'k': 'ac' + pid, 't': f"AtCoder {pid.upper().replace('_', ' ')} · {name}", 'r': f'diff {d}', 'u': f'https://atcoder.jp/contests/{cid}/tasks/{pid}'}
    raise SystemExit(f'no atcoder problem near {lo}-{hi}')

def task(k, t, u=None, n=None):
    d = {'k': k, 't': t}
    if u: d['u'] = u
    if n: d['n'] = n
    return d
cses = lambda i: task(f'cses{i}', f'CSES · {NAME[i]}', f'https://cses.fi/problemset/task/{i}')
read = lambda t, u: task('read:' + u, 'Read: ' + t, u)
LOG = lambda d: task(f'log{d}', 'Log each idea you missed in one line (box below)')
LC = lambda d: task(f'lc{d}', 'LeetCode daily question', 'https://leetcode.com/problemset/')
UP = lambda d: task(f'up{d}', 'Upsolve: if you got stuck, read the editorial, close it, then code it yourself')

# Known contests (IST). Everything later: check the contest pages.
CF_LIVE = {dt.date(2026, 10, 7): ('CF Round 2275 (Div 3), live 20:05–22:35. Your first rated round back. Aim A–C', 'https://codeforces.com/contest/2275'),
           dt.date(2026, 10, 10): ('CF Round 2271 (Div 1 + 2), live 20:35–23:35. Combined round, aim A–B', 'https://codeforces.com/contest/2271'),
           dt.date(2026, 10, 17): ('CF Round 2261 (Div 1 + 2), live 20:05–23:05', 'https://codeforces.com/contest/2261')}
CF_LATE = {dt.date(2026, 10, 11): ('CF Round 2274 (Div 2), 00:05 tonight. Optional: only if you can sleep in', 'https://codeforces.com/contest/2274')}
ABC_LIVE = {dt.date(2026, 10, 3): ('ABC 478, live 17:30–19:10. Your first live contest back. Aim A–C', 'https://atcoder.jp/contests/abc478'),
            dt.date(2026, 10, 11): ('ABC 479, live 17:30–19:10 (Sunday this week)', 'https://atcoder.jp/contests/abc479'),
            dt.date(2026, 10, 17): ('ABC 480, live 17:30–19:10. CF round at 20:05 too: do both if you feel fresh', 'https://atcoder.jp/contests/abc480')}
def abc_item(d):
    if d in ABC_LIVE: return task(f'abc{d}', *ABC_LIVE[d])
    return task(f'abc{d}', 'AtCoder ABC, live 17:30 if scheduled (check the page; some weeks it is Sunday)', 'https://atcoder.jp/contests/')

OCT6_LC = ['find-first-and-last-position-of-element-in-sorted-array', 'search-insert-position', 'first-bad-version', 'valid-perfect-square', 'find-peak-element']
PRE = {'cses1617', 'cses1618', 'cses1754', 'cses1072', 'cses1092'} | {'lcp:' + s for s in OCT6_LC}
# Read on their own before the reset: Alex Xu vol 1, ch 1–2.
PRE |= {'dz:scale'}
# Extra blocks on a date: work done off-plan, and problems that fill a pattern gap (see pat in curriculum.py).
EXTRA = {'2026-10-06': (5, 'Off plan', 'Binary search practice, done', [task('lcp:' + s, 'LeetCode · ' + s.replace('-', ' ').capitalize(), f'https://leetcode.com/problems/{s}/') for s in OCT6_LC]),
         '2026-10-09': (5, 'Any free slot', 'Pattern gap: binary search on the answer', [cses(1620), cses(1085)]),
         '2026-10-16': (5, 'Any free slot', 'Pattern gap: DSU', [cses(1676)])}
GAP_KEYS = {i['k'] for _, _, _, items in EXTRA.values() for i in items}
# Interview track starts Sunday Nov 1 (kick-off); the sheet itself starts Monday.
IV_FROM, SHEET_MIN, PHASE2_WEEKS = dt.date(2026, 11, 1), 180, 3
# Days already worked keep their exact content; their problems are never picked again.
BASE_PIN = {'2026-09-28': json.load(open('pin_2026-09-28.json'))}
PINNED = dict(BASE_PIN)
# Freeze every day up to today from the last published page, so a rebuild never rewrites days already worked.
_prev = pathlib.Path(__file__).resolve().parents[2] / 'public' / 'cp' / 'index.html'
if _prev.exists():
    _m = re.search(r'const DATA = (\{.*?\});\n', _prev.read_text(), re.S)
    for _d in json.loads(_m.group(1))['days'] if _m else []:
        if _d['date'] <= dt.date.today().isoformat() and _d.get('content'):
            PINNED.setdefault(_d['date'], _d['content'])
# Generation only knows the base pin; later freezes override at the end, so picks for future days never move.
PINNED_KEYS = {i['k'] for p in BASE_PIN.values() for blk in p['blocks'] for i in blk['items']}
for k in PINNED_KEYS:
    if k.startswith('cf'): used.add((int(re.match(r'cf(\d+)', k).group(1)), re.match(r'cf\d+(\w+)', k).group(1)))
    if k.startswith('ac'): aused.add(k[2:])
CFP = {(p['contestId'], p['index']): p for p in P['problems']}
def gap_item(g):
    if g[0] == 'lc': return task('lcp:' + g[1], 'LeetCode · ' + g[2], f'https://leetcode.com/problems/{g[1]}/')
    p = CFP[(g[1], g[2])]
    return {'k': f'cf{g[1]}{g[2]}', 't': f"CF {g[1]}{g[2]} · {p['name']}", 'r': p.get('rating'), 'u': f'https://codeforces.com/problemset/problem/{g[1]}/{g[2]}'}
for w in WEEKS:
    for g in w['gap']:
        if g[0] == 'cf': used.add((g[1], g[2]))
days = []
filters = []
refreshed = set()
def refresh(wi, iso):
    # Re-solve problems from 2 and 3 weeks back, so older patterns come round again. CSES first; speed weeks only have CF.
    def pool(w):
        items = [i for x in days if x['content'] and x['content']['week'] == w for b in x['content']['blocks'] for i in b['items']] if w >= 0 else []
        cses_ = [i for i in items if i['k'].startswith('cses') and i['k'] not in refreshed]
        return cses_ or [i for i in items if re.match(r'cf\d', i['k']) and i['k'] not in refreshed]
    a, b = pool(wi - 2), pool(wi - 3)
    picks = list({x['k']: x for x in [*a[len(a) // 2:len(a) // 2 + 1], *a[-1:], *b[-1:]]}.values())
    refreshed.update(x['k'] for x in picks)
    return [task(f'rv{iso}:{x["k"]}', 'Re-solve from a blank file · ' + x['t'], x.get('u'), 'Skip it if you never solved it. Under 15 minutes means the pattern stuck.') for x in picks]
B = lambda o, time, label, items: {'o': o, 'time': time, 'label': label, 'items': items}
weeks = []
LCW = lambda d: B(1, '08:00–09:30', 'LeetCode Weekly', [task(f'lcw{d}', 'LeetCode Weekly Contest, live', 'https://leetcode.com/contest/')])
def cp_week(wi, w, base=None):
    base = base or START + dt.timedelta(wi * 7)
    weeks.append({'name': w['name'], 'stage': w['stage'], 'note': w['note'], 'ac': w['ac'], 'pat': w['pat']})
    lo, hi, tags = w['cf']
    ft, ftags, flo, fhi, ftarget = w['flt']
    fkey = f'w{wi}'
    filters.append({'key': fkey, 'week': wi, 'title': ft, 'lo': flo, 'hi': fhi, 'tags': ftags, 'target': ftarget, 'url': furl(ftags, flo, fhi)})
    speed = w['name'].startswith('Speed week')
    cs = [i for i in w['cses'] if f'cses{i}' not in PRE | PINNED_KEYS | GAP_KEYS | cses_taken]; rd = w['rd']
    # Spread the week's CSES over its weekdays that aren't pinned, at most 3 a day.
    free = [wd for wd in range(5) if (base + dt.timedelta(wd)).isoformat() not in BASE_PIN]
    per = -(-len(cs) // len(free)) if cs else 0
    chunk = {wd: cs[j * per:(j + 1) * per][:3] for j, wd in enumerate(free)}
    for wd in range(7):
        d = base + dt.timedelta(wd); iso = d.isoformat()
        # content: weekday plans shift over off days, weekend plans follow their week. fixed: stays on its date.
        if wd < 5:
            today_cs = chunk.get(wd, [])
            today_rd = rd[wd::5] if rd else []
            if speed:
                a = B(1, '09:00–10:30', 'Virtual contest', [task(f'virt{iso}', 'Virtual Div 2 you have not seen (2h). Start at 09:00 sharp', 'https://codeforces.com/contests')])
                bb = B(2, '10:45–12:00', 'Upsolve', [task(f'upv{iso}', 'Upsolve the first two problems you missed')])
            else:
                a = B(1, '09:00–10:30', 'Learn + CSES' if today_cs else 'Codeforces', [read(t, u) for t, u in today_rd] + [cses(i) for i in today_cs] + ([] if today_cs else [cf_pick(lo, hi, tags)]))
                bb = B(2, '10:45–12:00', 'Codeforces', [cf_pick(lo, hi, tags), UP(iso)])
            if wd == 2 and w['gap'] and not speed: gap_blk = B(5, 'Any free slot', 'Pattern gap', [gap_item(g) for g in w['gap']])
            else: gap_blk = None
            ev = B(4, '20:00–22:00', 'Evening block', [task(f'flt{fkey}_{iso}', f'Filter · {ft} {flo}–{fhi}, one problem', furl(ftags, flo, fhi), 'Sorted by most solved. Skip green ones.'), ac_pick(*w['ac'])])
            content = [a, bb, ev] + ([gap_blk] if gap_blk else [])
            fixed = [B(3, '13:30–14:00', 'LeetCode', [LC(iso)])]
            if d in CF_LIVE: fixed.append(B(4, '20:00–22:00', 'Live round tonight. This replaces the evening block', [task(f'cf{d}', *CF_LIVE[d])]))
            fixed.append(B(6, '22:00', 'Wind down', [LOG(iso)]))
        elif wd == 5:
            upv = [task(f'upv{iso}', 'Upsolve the first problem you missed in the virtual')]
            if d + dt.timedelta(1) == IV_FROM:
                upv += refresh(wi, iso) + [task(f'plan{iso}', 'Read next week in this tracker')]
            content = [B(1, '09:00–11:00', 'Virtual contest', [task(f'virt{iso}', 'Virtual Div 2 you have not seen (2h)', 'https://codeforces.com/contests')]),
                       B(2, '11:15–12:45', 'Upsolve + re-solve older weeks' if len(upv) > 1 else 'Upsolve', upv)]
            fixed = [B(3, 'After lunch', 'LeetCode', [LC(iso)]), B(4, '17:30–19:10', 'AtCoder', [abc_item(d)])]
            if d in CF_LIVE: fixed.append(B(5, 'Evening', 'Codeforces live', [task(f'cf{d}', *CF_LIVE[d])]))
            fixed.append(B(6, '22:00', 'Wind down', [LOG(iso)]))
        else:
            review = refresh(wi, iso) + [task(f'plan{iso}', 'Read next week in this tracker')]
            if w['stage'] >= 2: review.append(task(f'div1{iso}', 'This week\'s Codeforces: register for Div 1 if you are 1900+, otherwise Div 2 or Edu. Div 1 + 2 combined rounds count either way', 'https://codeforces.com/contests'))
            if d == IV_FROM:
                # Weekly review already ran on Saturday.
                content = [B(2, '09:30–12:00', 'Interview track starts tomorrow', [
                    task('ko-read', 'Read the Interview track on the Roadmap tab, and the new Routine'),
                    task('ko-setup', 'Make one C++ file per sheet topic in your CP folder, and a notes file for design'),
                    task(f'ups{iso}', 'Upsolve ABC D and E'),
                    task('ko-ahead', "Time left? Start Monday's sheet list. Ticks carry over")])]
            else:
                content = [B(1, '09:30–11:30', 'Upsolve', [task(f'ups{iso}', 'Upsolve ABC D and E, and the Codeforces round if you did one')]),
                           B(2, '11:30–12:30', 'Re-solve older weeks', review)]
            if w['stage'] >= 2: content.append(B(4, '17:30–19:30', 'AtCoder ARC', [task(f'arc{iso}', 'ARC, live if scheduled (usually Sunday 17:30 IST). Aim A–B', 'https://atcoder.jp/contests/')]))
            fixed = [B(3, 'After lunch', 'LeetCode', [LC(iso)])] + ([LCW(iso)] if d >= IV_FROM else [])
            if d in ABC_LIVE: fixed.append(B(4, '17:30–19:10', 'AtCoder', [abc_item(d)]))
            if d in CF_LATE: fixed.append(B(5, 'Late night', 'Codeforces (optional)', [task(f'cf{d}', *CF_LATE[d])]))
            if d.month != (d + dt.timedelta(7)).month:
                fixed.append(B(5, 'Evening', 'Month retro', [
                    task(f'retro{iso}', 'Compare rating and solved count to a month ago. Read the log. Name the 2 topics you missed most'),
                    task(f'retro2{iso}', 'Check the stage exit checklist on the Roadmap tab. If the plan and your rating disagree, ask for a regenerated plan')]))
            fixed.append(B(6, 'Afternoon', 'Rest', [task(f'rest{iso}', 'Take the afternoon off. Rest is part of the plan')]))
            fixed.append(B(7, '22:00', 'Wind down', [LOG(iso)]))
        if iso in PINNED:
            content = PINNED[iso]['blocks']
        if iso in EXTRA and not any(b['label'] == EXTRA[iso][2] for b in content):
            content = content + [B(*EXTRA[iso])]
        days.append({'date': iso, 'dow': d.strftime('%a'), 'label': d.strftime('%b %-d'), 'cls': 'wd' if wd < 5 else 'we',
                     'fixed': fixed, 'content': {'week': wi, 'blocks': content}})
def add_day(d, wi, fixed, content):
    iso = d.isoformat()
    if iso in PINNED:
        content = PINNED[iso]['blocks']
    days.append({'date': iso, 'dow': d.strftime('%a'), 'label': d.strftime('%b %-d'), 'cls': 'wd' if d.weekday() < 5 else 'we',
                 'fixed': fixed, 'content': {'week': wi, 'blocks': content}})

# ---- Interview track: sheet mornings, design at midday, CP on the same topic in the evening ----
FROZEN = {i['k'] for p in PINNED.values() for blk in p['blocks'] for i in blk['items']}
cses_taken = set()
SHEET = IV.sheet_items()
sheet_q, hld_q, lld_q, bh_q = list(SHEET), list(IV.HLD), list(IV.LLD), list(IV.BEHAVIOURAL)
sheet_on = []  # (date, item) for the Saturday re-solve
CSEC = {s['name']: s for s in CS}
def iv_cses(sec):
    for name in [sec] + IV.CP_FALLBACK:
        for i, _ in CSEC[name]['tasks']:
            if f'cses{i}' not in cses_taken:
                cses_taken.add(f'cses{i}'); return cses(i)
def sheet_chunk():
    items, mins = [], 0
    while sheet_q and (not items or mins + sheet_q[0]['min'] <= SHEET_MIN):
        x = sheet_q.pop(0); mins += x['min']; items.append(x)
    return items
def design(wd, phase, iso):
    if phase == 2 and wd == 2:
        return task(f'dmock{iso}', 'Design mock (45 min) with a peer: they pick one of the cases you have done, you drive it')
    q = (lld_q if wd == 4 else hld_q) if phase == 1 else (bh_q if wd == 4 else hld_q)
    q = q or hld_q or lld_q
    if q: return dict(q.pop(0))
    return task(f'dredo{iso}', 'Redo a design case you have done, from memory, in 45 minutes. Then compare with the book and note what you missed')
TIMED_NOTE = 'LeetCode problemset: filter by this topic and difficulty, Status: Todo. Plain editor, no autocomplete. Say the approach and complexity first, test by hand before you run.'
topic_i = 0
def iv_week(wi, last):
    global topic_i
    base = START + dt.timedelta(wi * 7)
    phase = 1 if sheet_q else 2
    tops = []
    for wd in range(7):
        d = base + dt.timedelta(wd); iso = d.isoformat()
        if wd < 5:
            chunk = sheet_chunk()
            if chunk:
                top = Counter(x['topic'] for x in chunk).most_common(1)[0][0]
                tops += [t for t in dict.fromkeys(x['topic'] for x in chunk) if t not in tops]
                sheet_on.extend((d, x) for x in chunk)
                items = [task(x['k'], x['t'], x['u'], x.get('n')) for x in chunk]
                items[0]['n'] = ' '.join(filter(None, [items[0].get('n'), '25 min each, approach and complexity out loud first. Solved it before? Re-solve in 10 minutes.']))
                morning = B(1, '09:00–12:00', f'DSA sheet · {IV.short(top)}', items)
                sec, ctags = IV.CP[top]
                ev = [iv_cses(sec), cf_pick(1200, 1400, ctags)]
            else:
                t = IV.PHASE2_TOPICS
                ta, tb, tc = t[topic_i % len(t)], t[(topic_i + 5) % len(t)], t[(topic_i + 10) % len(t)]; topic_i += 1
                LCPS = 'https://leetcode.com/problemset/'
                morning = B(1, '09:00–12:00', 'Interview mode: timed set', [
                    task(f'tm{iso}a', f'Unseen medium · {ta} · 25 min', LCPS, TIMED_NOTE),
                    task(f'tm{iso}b', f'Unseen medium · {tb} · 25 min', LCPS),
                    task(f'tm{iso}c', f'Unseen hard · {tc} · 45 min', LCPS)])
                ev = [iv_cses(IV.CP_FALLBACK[wd % 3]), cf_pick(1300, 1500, [])]
            dz = design(wd, 1 if chunk else 2, iso)
            content = [morning] + ([B(2, '12:30–13:30', 'Behavioural' if dz['k'].startswith('dz:bh') else 'Design', [dz])]) + \
                      [B(4, '20:00–22:00', 'Evening block', ev)]
            fixed = [B(3, '13:30–14:00', 'LeetCode', [LC(iso)])]
            if d in CF_LIVE: fixed.append(B(4, '20:00–22:00', 'Live round tonight. This replaces the evening block', [task(f'cf{d}', *CF_LIVE[d])]))
            fixed.append(B(6, '22:00', 'Wind down', [LOG(iso)]))
        elif wd == 5:
            # Re-solve two harder sheet problems from 1–2 weeks back.
            old = [x for od, x in sheet_on if 6 <= (d - od).days <= 13 and x['k'] not in refreshed]
            picks = sorted(old, key=lambda x: -x['min'])[:3]
            refreshed.update(x['k'] for x in picks)
            rv = [task(f'rv{iso}:{x["k"]}', 'Re-solve from a blank file · ' + x['t'], x['u'], 'Under 15 minutes means the pattern stuck.') for x in picks]
            if phase == 1:
                content = [B(1, '09:00–11:00', 'Virtual contest', [task(f'virt{iso}', 'Virtual Div 2 you have not seen (2h)', 'https://codeforces.com/contests')]),
                           B(2, '11:15–12:45', 'Upsolve + re-solve', [task(f'upv{iso}', 'Upsolve the first problem you missed in the virtual')] + rv + [task(f'plan{iso}', 'Read next week in this tracker')])]
            else:
                content = [B(1, '09:00–10:00', 'Mock coding interview', [task(f'mock{iso}', 'Mock coding interview (45 min + feedback) with a peer or a friend. Two problems, talk the whole time')]),
                           B(2, '10:15–11:30', 'Re-solve', rv + [task(f'plan{iso}', 'Read next week in this tracker')])]
            fixed = [B(3, 'After lunch', 'LeetCode', [LC(iso)]), B(4, '17:30–19:10', 'AtCoder', [abc_item(d)]), B(6, '22:00', 'Wind down', [LOG(iso)])]
        else:
            content = [B(2, '09:30–12:00', 'Catch-up', [
                task(f'cu{iso}', "Finish this week's unticked sheet and design items. All done? Start Monday's list. Ticks carry over"),
                task(f'ups{iso}', 'Upsolve the LeetCode Weekly and ABC D and E')])]
            if last:
                content.append(B(3, '12:00–12:30', 'Readiness gates', [task(f'gate{iso}_{i}', g) for i, g in enumerate(IV.GATES)] +
                                 [task(f'gate{iso}_ask', 'All four met: ask for a Google referral. Not yet: ask for another interview week here')]))
            fixed = [LCW(iso), B(3, 'After lunch', 'LeetCode', [LC(iso)]), B(6, 'Afternoon', 'Rest', [task(f'rest{iso}', 'Take the afternoon off. Rest is part of the plan')])]
            if d.month != (d + dt.timedelta(7)).month:
                fixed.append(B(5, 'Evening', 'Month retro', [task(f'retro{iso}', 'Count sheet problems, design topics and mocks done this month. Read the log. Name the 2 topics you missed most')]))
            fixed.append(B(7, '22:00', 'Wind down', [LOG(iso)]))
        add_day(d, wi, fixed, content)
    name = 'Interview · ' + ', '.join(IV.short(t) for t in tops[:3]) + (' …' if len(tops) > 3 else '') if phase == 1 and tops else 'Interview mode: timed sets and mocks'
    weeks.append({'name': name, 'stage': 'interview', 'ac': None, 'pat': [],
                  'note': 'Mornings: sheet. 12:30: design. Evenings: CP on the same topic.' if phase == 1 else 'Mornings: unseen timed problems. Mocks on Wednesday (design) and Saturday (coding).'})
    filters.append(None)
    return phase

# ---- Reset (Dec 18): warm-up, two light travel weeks, then the core block from Jan 4, then interview mode ----
# Weekday plans before RESET only fill weekdays before RESET on the page, so old off days never push into the new plan.
RESET, CORE = dt.date(2026, 12, 18), dt.date(2027, 1, 4)
def fixed_for(d, contest):
    iso, wd = d.isoformat(), d.weekday()
    f = [B(3, '13:30–14:00' if wd < 5 else 'After lunch', 'LeetCode', [LC(iso)])]
    if wd == 6:
        if contest: f.append(LCW(iso))
        f.append(B(6, 'Afternoon', 'Rest', [task(f'rest{iso}', 'Take the afternoon off. Rest is part of the plan')]))
        if d.month != (d + dt.timedelta(7)).month:
            f.append(B(5, 'Evening', 'Month retro', [task(f'retro{iso}', 'Count sheet problems, design topics, mocks and applications this month. Read the log. Name the 2 topics you missed most')]))
    f.append(B(7 if wd == 6 else 6, '22:00', 'Wind down', [LOG(iso)]))
    return f
def reset_plan(wi):
    # Fresh start: the whole sheet from problem 1, solved-before or not.
    todo = list(SHEET)
    hq = [x for x in IV.HLD if x['k'] != 'dz:scale']
    lq, jq, late = list(IV.LLD), list(IV.JOB), list(IV.JOB_LATE)
    sheet_on = []
    def sheet_day(day, budget=120):
        chunk, mins = [], 0
        while todo and (not chunk or mins + todo[0]['min'] <= budget):
            x = todo.pop(0); mins += x['min']; chunk.append(x)
        sheet_on.extend((day, x) for x in chunk)
        items = [task(x['k'], x['t'], x['u'], x.get('n')) for x in chunk]
        if items: items[0]['n'] = ' '.join(filter(None, [items[0].get('n'), '25 min each, approach and complexity out loud first.']))
        return chunk, items
    def job(iso):
        if jq: return dict(jq.pop(0))
        return task(f'jf{iso}', IV.JOB_IDLE)
    def ev(iso): return B(4, '20:00–21:00', 'Job prep', [job(iso)])
    def rv(iso, x, n=None): return task(f'rv{iso}:{x["k"]}', 'Re-solve from a blank file · ' + x['t'], x['u'], n)
    def timed(iso, kinds):
        out = []
        for j, (top, lvl, m) in enumerate(kinds):
            out.append(task(f'tm{iso}{"abc"[j]}', f'Unseen {lvl} · {top} · {m} min', 'https://leetcode.com/problemset/', TIMED_NOTE if j == 0 else None))
        return out
    def week(name, note, stage='interview'):
        weeks.append({'name': name, 'stage': stage, 'ac': None, 'pat': [], 'note': note}); filters.append(None)

    # Warm-up: Fri Dec 18 – Tue Dec 22.
    for d in (RESET + dt.timedelta(i) for i in range(5)):
        iso, wd = d.isoformat(), d.weekday()
        if wd < 5:
            content = [B(1, '09:00–11:00', 'DSA sheet · Arrays', sheet_day(d)[1]),
                       B(2, '11:00–12:00', 'Design', [dict(hq.pop(0))]), ev(iso)]
        elif wd == 5:
            content = [B(1, '09:00–10:00', 'Re-solve', [rv(iso, x, 'From a blank file. Under 15 minutes means the pattern stuck.') for x in sorted([x for _, x in sheet_on], key=lambda x: -x['min'])[:2]]), ev(iso)]
        else:
            content = [B(2, '09:30–11:00', 'Plan', [task(f'plan{iso}', 'Read the reset plan: Routine and Roadmap tabs, and the next three weeks here'),
                                                    task(f'cu{iso}', 'Finish anything unticked from Friday and Saturday')])]
        add_day(d, wi, fixed_for(d, True), content)
    week('Fresh start · Arrays', 'The sheet from problem 1, two hours a morning. Design at 11:00. Evenings: job prep.')
    wi += 1

    # Light weeks while travelling: Wed Dec 23 – Sun Jan 3.
    LIGHT = 'Travel days: one reading and the next sheet problem. Skip the problem if the day is full; mark the day off if you can do neither.'
    for lo, hi in ((dt.date(2026, 12, 23), dt.date(2026, 12, 27)), (dt.date(2026, 12, 28), dt.date(2027, 1, 3))):
        for d in (lo + dt.timedelta(i) for i in range((hi - lo).days + 1)):
            iso, wd = d.isoformat(), d.weekday()
            if wd < 5:
                items = [dict(hq.pop(0))] + sheet_day(d, 25)[1][:1]
                items[0]['n'] = ' '.join(filter(None, [items[0].get('n'), LIGHT]))
                content = [B(1, 'Any time, 1 hour', 'Light: design reading', items)]
            else:
                content = [B(1, 'Any time, 1 hour', 'Light: job prep', [job(iso)])]
            add_day(d, wi, fixed_for(d, False), content)
        week('Light week · travel', 'One design reading and the next sheet problem a day. Weekends: one job prep item.')
        wi += 1

    # Core: the sheet in the mornings until it is done.
    d, c = CORE, 0
    while todo:
        tops = []
        for wd in range(7):
            day = d + dt.timedelta(wd); iso = day.isoformat()
            if wd < 5:
                chunk, items = sheet_day(day)
                if chunk:
                    top = Counter(x['topic'] for x in chunk).most_common(1)[0][0]
                    tops += [t for t in dict.fromkeys(x['topic'] for x in chunk) if t not in tops]
                    morning = B(1, '09:00–11:00', f'DSA sheet · {IV.short(top)}', items)
                else:
                    morning = B(1, '09:00–11:00', 'Timed set', timed(iso, [('any topic from the sheet', 'medium', 25), ('any topic from the sheet', 'medium', 25), ('any topic from the sheet', 'hard', 45)]))
                q = (lq if wd == 4 else hq) or hq or lq
                dz = dict(q.pop(0)) if q else task(f'dredo{iso}', 'Redo a design case you have done, from memory, in 45 minutes. Then compare with the book and note what you missed')
                content = [morning, B(2, '11:00–12:00', 'Design', [dz]), ev(iso)]
            elif wd == 5:
                old = [x for od, x in sheet_on if 6 <= (day - od).days <= 13 and x['k'] not in refreshed]
                picks = sorted(old, key=lambda x: -x['min'])[:3]
                refreshed.update(x['k'] for x in picks)
                if c < 2:
                    first = B(1, '09:00–10:30', 'Timed set', timed(iso, [('a topic from this week', 'medium', 25), ('a topic from last week', 'medium', 25)]))
                elif c % 2 == 0:
                    first = B(1, '09:00–10:00', 'Mock coding interview', [task(f'mock{iso}', 'Mock coding interview (45 min + feedback) with a peer or on a mock platform. Two problems, talk the whole time')])
                else:
                    first = B(1, '09:00–10:00', 'Design mock', [task(f'dmock{iso}', 'Design mock (45 min) with a peer: they pick one of the cases you have done, you drive it')])
                content = [first, B(2, '10:45–12:00', 'Re-solve', [rv(iso, x, 'Under 15 minutes means the pattern stuck.') for x in picks] + [task(f'plan{iso}', 'Read next week in this tracker')])]
            else:
                content = [B(2, '09:30–12:00', 'Catch-up', [task(f'cu{iso}', "Finish this week's unticked sheet, design and job items. All done? Start Monday's list. Ticks carry over"),
                                                            task(f'ups{iso}', 'Upsolve the LeetCode Weekly')])]
            add_day(day, wi, fixed_for(day, True), content)
        week('Interview · ' + ', '.join(IV.short(t) for t in tops[:3]) + (' …' if len(tops) > 3 else ''),
             'Mornings: sheet, 2 hours. 11:00: design. Evenings: job prep, 1 hour. Saturday: timed set or mock. Sunday: LeetCode Weekly and catch-up.')
        wi += 1; c += 1; d += dt.timedelta(7)

    # Interview mode: timed sets, mocks, applications. Gates on the last Sunday.
    t = IV.PHASE2_TOPICS
    for p in range(PHASE2_WEEKS):
        for wd in range(7):
            day = d + dt.timedelta(wd); iso = day.isoformat(); k = p * 5 + wd
            if wd < 5:
                morning = B(1, '09:00–11:00', 'Interview mode: timed set', timed(iso, [(t[k % len(t)], 'medium', 25), (t[(k + 5) % len(t)], 'medium', 25), (t[(k + 10) % len(t)], 'hard', 45)]))
                if wd == 3:
                    # Amazon and Rubrik start with a HackerRank OA; failing it starts the cooldown too.
                    morning = B(1, '09:00–10:30', 'Online assessment practice', [task(f'oa{iso}', 'OA simulation: 2 unseen problems (medium + hard) in 90 minutes on HackerRank or LeetCode, no peeking. Score it like a judge: all tests pass or it counts as 0', 'https://www.hackerrank.com/dashboard')])
                if wd == 2: dz = task(f'dmock{iso}', 'Design mock (45 min) with a peer: they pick one of the cases you have done, you drive it')
                elif hq: dz = dict(hq.pop(0))
                else: dz = task(f'dredo{iso}', 'Redo a design case you have done, from memory, in 45 minutes. Then compare with the book and note what you missed')
                evening = B(4, '20:00–21:00', 'Job prep', [dict(late.pop(0)) if late else job(iso)])
                content = [morning, B(2, '11:00–12:00', 'Design', [dz]), evening]
            elif wd == 5:
                old = [x for od, x in sheet_on if x['k'] not in refreshed]
                picks = sorted(old, key=lambda x: -x['min'])[:2]
                refreshed.update(x['k'] for x in picks)
                content = [B(1, '09:00–10:00', 'Mock coding interview', [task(f'mock{iso}', 'Mock coding interview (45 min + feedback) with a peer or on a mock platform. Two problems, talk the whole time')]),
                           B(2, '10:15–11:30', 'Re-solve', [rv(iso, x, 'Under 15 minutes means the pattern stuck.') for x in picks] + [task(f'plan{iso}', 'Read next week in this tracker')])]
            else:
                content = [B(2, '09:30–12:00', 'Catch-up', [task(f'cu{iso}', "Finish this week's unticked items, and prepare for any interviews coming up"), task(f'ups{iso}', 'Upsolve the LeetCode Weekly')])]
                if p == PHASE2_WEEKS - 1:
                    content.append(B(3, '12:00–12:30', 'Readiness gates', [task(f'gate{iso}_{i}', g) for i, g in enumerate(IV.GATES)] +
                                     [task(f'gate{iso}_ask', 'All met: send every application from your plan, within 2 weeks, Google last. Not yet: do not apply (a fail locks a company for 6–12 months); ask for another interview week here')]))
            add_day(day, wi, fixed_for(day, True), content)
        week('Interview mode: timed sets, mocks, applications', 'Mornings: unseen timed problems. Mocks on Wednesday (design) and Saturday (coding). Evenings: applications.')
        wi += 1; d += dt.timedelta(7)
    return wi, d

for wi in range(5):
    cp_week(wi, WEEKS[wi])
cses_taken |= {k for k in FROZEN | PRE | GAP_KEYS if k.startswith('cses')}
for k in FROZEN:
    if re.match(r'cf\d', k): used.add((int(re.match(r'cf(\d+)', k).group(1)), re.match(r'cf\d+(\w+)', k).group(1)))
# Weeks 6–12 as first published; everything from RESET is replaced by the reset plan below.
for wi in range(5, 12):
    iv_week(wi, False)
days[:] = [d for d in days if d['date'] < RESET.isoformat()]
wi, base = reset_plan(12)
IV_WEEKS = (5, wi)
for w in WEEKS[5:]:
    cp_week(wi, w, base); wi += 1; base += dt.timedelta(7)
# Buffer dates with only fixed blocks, so content pushed back by off days still has somewhere to land.
for i in range(60):
    d = base + dt.timedelta(i); iso = d.isoformat(); wd = d.weekday()
    fixed = [B(3, '13:30–14:00' if wd < 5 else 'After lunch', 'LeetCode', [LC(iso)])]
    if wd == 5: fixed.append(B(4, '17:30–19:10', 'AtCoder', [abc_item(d)]))
    fixed.append(B(6, '22:00', 'Wind down', [LOG(iso)]))
    days.append({'date': iso, 'dow': d.strftime('%a'), 'label': d.strftime('%b %-d'), 'cls': 'wd' if wd < 5 else 'we', 'fixed': fixed, 'content': None})

# Technique on every problem, frozen days included: x is what the revisit matches on, xd the detail.
SHEET_TECH = json.load(open('sheet_tech.json'))
CF_TAGS = {f"cf{p['contestId']}{p['index']}": [t for t in p['tags'] if not t.startswith('*')] for p in P['problems']}
def tech(i):
    k = i['k']
    if k.startswith('cses') and int(k[4:]) in CSES_TECH:
        x, xd = CSES_TECH[int(k[4:])]; i['x'] = x
        if xd: i['xd'] = xd
    elif k in SHEET_TECH: i['x'] = SHEET_TECH[k]
    elif re.match(r'cf\d', k) and CF_TAGS.get(k): i['xd'] = ', '.join(CF_TAGS[k])
for d in days:
    for blk in d['fixed'] + (d['content']['blocks'] if d['content'] else []):
        for i in blk['items']: tech(i)
data = {'reset': RESET.isoformat(), 'stages': STAGES, 'rules': RULES, 'weeks': weeks, 'days': days, 'filters': filters, 'cses': CS,
        'preDone': sorted(PRE), 'sheet': [x['k'] for x in SHEET], 'gates': IV.GATES}
html = open('template.html').read().replace('/*DATA*/null', json.dumps(data, ensure_ascii=False))
open(pathlib.Path(__file__).resolve().parents[2] / 'public' / 'cp' / 'index.html', 'w').write(html)
print(len(weeks), 'weeks, interview weeks', IV_WEEKS[0] + 1, '–', IV_WEEKS[1], ',', len(SHEET), 'sheet problems,', days[-1]['date'], 'last day,', sum(len(x['items']) for d in days for x in d['fixed'] + (d['content']['blocks'] if d['content'] else [])), 'items,', len(html) // 1024, 'KB')
