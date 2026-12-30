"""Builds public/cp/index.html: one undated queue of units (CSES + sheet gaps + Codeforces) and a design track."""
import json, os, pathlib, random
os.chdir(pathlib.Path(__file__).resolve().parent)
import interview as IV
from cses_tech import T as CSES_TECH

START = '2026-12-31'  # fresh start: LeetCode solves before this do not count
AWAY = [('2027-02-18', '2027-03-01')]
CS = {s['name']: s['tasks'] for s in json.load(open('cses.json'))}
SHEET_TECH = json.load(open('sheet_tech.json'))
title = lambda x: x['t'].split(' · ', 1)[1]

# ---- Sheet problems CSES already covers by technique; everything else is a gap and goes into a unit ----
COVERED = {
    'Arrays': {"Kadane's Algorithm", 'Grid unique paths', 'Two Sum', '4 Sum', 'Count subarrays with given xor K', 'Longest Substring Without Repeating Characters'},
    'Hashing': None, 'Mathematics': None,
    'Sliding Window and Two Pointers': {'Maximum Points You Can Obtain from Cards', 'Max Consecutive Ones III', 'Longest Substring With At Most K Distinct Characters',
                                        'Number of Substrings Containing All Three Characters', 'Binary Subarrays With Sum', 'Count number of Nice subarrays'},
    'Linked List': {'3 Sum', 'Remove duplicates from sorted array', 'Maximum Consecutive Ones'},
    'Greedy Algorithms': {'N meetings in one room', 'Minimum number of platforms required for a railway', 'Fractional Knapsack', 'Minimum coins', 'Assign Cookies', 'Non-overlapping Intervals'},
    'Recursion and Backtracking': {'Permutations of a String', 'N Queen', 'Power Set', 'Rat in a Maze'},
    'Binary Search': {'Allocate Minimum Number of Pages', 'Aggressive Cows', 'Find Nth root of a number', 'Koko eating bananas', 'Book Allocation Problem'},
    'Heaps': {'Implement Max Heap', 'Heapify Algorithm', 'Build heap from a given Array'},
    'Stack and Queues': {'Next Smaller Element', 'Sliding Window Maximum', 'Rotten Oranges', 'LRU Cache'},
    'Strings': {'Longest Palindrome in a String', 'KMP Algorithm or LPS array', 'Rabin Karp Algorithm', 'Z function'},
    'Binary Trees': {'Find Median in a Stream', 'Distinct Numbers in Each Subarray'},
    'Graphs': 'only', 'Dynamic Programming': 'only',
    'Tries': {'Number of distinct substrings in a string', 'Maximum Xor with an element from an array'},
    'Bit Manipulation': {'Power Set Bit Manipulation'},
}
ONLY = {'Graphs': {'Clone Graph', 'Alien Dictionary', 'Word ladder I', 'Word ladder II'},
        'Dynamic Programming': {'Matrix chain multiplication', 'Super Egg Drop', 'Word Break', 'Best time to buy and sell stock with transaction fees',
                                'Best time to buy and sell stock IV', 'Wildcard matching', 'Palindrome partitioning II'}}
# Sheet topic -> segment; a few titles sit better with another segment.
SEG = {'Arrays': 'arrays', 'Sliding Window and Two Pointers': 'window', 'Linked List': 'linked', 'Greedy Algorithms': 'greedy', 'Recursion and Backtracking': 'backtracking',
       'Binary Search': 'binsearch', 'Heaps': 'heaps', 'Stack and Queues': 'stacks', 'Strings': 'easy-strings', 'Binary Trees': 'bt', 'Binary Search Trees': 'bst',
       'Graphs': 'graphs', 'Dynamic Programming': 'dp', 'Tries': 'strings1', 'Bit Manipulation': 'bits'}
MOVE = {'Count Inversions': 'greedy', 'Reverse Pairs': 'greedy', 'Trapping Rainwater': 'stacks', 'Valid Paranthesis Checker': 'stacks',
        'Kth largest element in a stream of running integers': 'heaps', 'Shortest Palindrome': 'strings1', 'Minimum insertions to make string palindrome': 'dp'}
gaps = {}
for x in IV.sheet_items():
    t, top = title(x), x['topic']
    c = COVERED.get(top, set())
    if c is None or (c == 'only' and t not in ONLY[top]) or (isinstance(c, set) and t in c):
        continue
    gaps.setdefault(MOVE.get(t, SEG[top]), []).append(x)

# ---- Units: (segment id, label, CSES ids, Codeforces tags) in solving order ----
ids = lambda sec, lo=0, hi=None: [i for i, _ in CS[sec][lo:hi]]
STR1 = [1753, 1732, 1733, 2107, 1110, 1111, 3138, 1149]
UNITS = [
    ('Introductory', 25, (1000, 1200), [
        ('intro-a', 'CSES Introductory, first half', ids('Introductory Problems', 0, 14), ['implementation', 'math']),
        ('arrays', 'Sheet: array tricks', [], ['implementation', 'greedy']),
        ('intro-b', 'CSES Introductory, second half', ids('Introductory Problems', 14), ['brute force', 'bitmasks']),
        ('backtracking', 'Sheet: backtracking', [], ['brute force']),
        ('easy-strings', 'Sheet: easy strings', [], ['strings']),
        ('bits', 'Sheet: bits', [], ['bitmasks'])]),
    ('Sorting and searching', 30, (1100, 1300), [
        ('sort-a', 'CSES Sorting and Searching, first part', ids('Sorting and Searching', 0, 22), ['sortings', 'greedy', 'two pointers']),
        ('greedy', 'Sheet: greedy and merge-sort counting', [], ['greedy', 'sortings']),
        ('heaps', 'Sheet: heaps', [], ['data structures', 'greedy']),
        ('sort-b', 'CSES Sorting and Searching, second part', ids('Sorting and Searching', 22), ['binary search', 'two pointers']),
        ('binsearch', 'Sheet: binary search variants', [], ['binary search']),
        ('stacks', 'Sheet: stacks and queues', [], ['data structures'])]),
    ('Sliding window and pointer structures', 30, (1200, 1400), [
        ('window', 'CSES Sliding Window', [i for i in ids('Sliding Window Problems') if i != 3223], ['two pointers']),
        ('linked', 'Sheet: linked lists', [], ['two pointers', 'implementation']),
        ('bt', 'Sheet: binary trees', [], ['trees', 'dfs and similar']),
        ('bst', 'Sheet: binary search trees', [], ['trees', 'dfs and similar'])]),
    ('Maths, part 1', 35, (1200, 1400), [('maths1', 'CSES Mathematics: number theory and combinatorics', ids('Mathematics', 0, 18), ['math', 'number theory', 'combinatorics'])]),
    ('Strings, part 1', 40, (1300, 1500), [('strings1', 'CSES String Algorithms: matching and palindromes, then tries', STR1, ['strings', 'hashing'])]),
    ('Dynamic programming', 45, (1300, 1600), [('dp', 'CSES Dynamic Programming, then the sheet gaps', ids('Dynamic Programming'), ['dp'])]),
    ('Graphs', 45, (1400, 1600), [('graphs', 'CSES Graph Algorithms, then the sheet gaps', ids('Graph Algorithms'), ['graphs', 'dfs and similar', 'shortest paths', 'dsu'])]),
    ('Range queries', 50, (1500, 1700), [('range', 'CSES Range Queries', ids('Range Queries') + [3223], ['data structures'])]),
    ('Trees', 50, (1500, 1700), [('trees', 'CSES Tree Algorithms', ids('Tree Algorithms'), ['trees'])]),
    ('Maths and strings part 2, counting', 70, (1600, 1800), [
        ('maths2', 'CSES Mathematics: matrices, probability, games', ids('Mathematics', 18), ['math', 'probabilities', 'games']),
        ('strings2', 'CSES String Algorithms: suffix structures', [i for i in ids('String Algorithms') if i not in STR1], ['strings']),
        ('counting', 'CSES Counting Problems', ids('Counting Problems'), ['combinatorics', 'dp'])]),
    ('Advanced graphs', 70, (1700, 1900), [('advgraph', 'CSES Advanced Graph Problems', ids('Advanced Graph Problems'), ['graphs', 'trees'])]),
    ('Later: the other five sections', 70, (1700, 1900), [
        ('bitwise', 'CSES Bitwise Operations', ids('Bitwise Operations'), ['bitmasks']),
        ('construct', 'CSES Construction Problems', ids('Construction Problems'), ['constructive algorithms']),
        ('interactive', 'CSES Interactive Problems', ids('Interactive Problems'), ['interactive']),
        ('geometry', 'CSES Geometry', ids('Geometry'), ['geometry']),
        ('advtech', 'CSES Advanced Techniques', ids('Advanced Techniques'), ['data structures', 'dp'])]),
]
NAME = {i: t for tasks in CS.values() for i, t in tasks}

# ---- Codeforces picks: never solved or tried, most-solved first, never reused ----
P = json.load(open('probs.json'))['result']
stats = {(s['contestId'], s['index']): s['solvedCount'] for s in P['problemStatistics']}
seen = {f"cf{s['problem'].get('contestId')}{s['problem']['index']}" for s in json.load(open('status.json'))['result']}
seen |= set(json.load(open('../../public/cp/progress.json'))['cf'])
def cf_pick(lo, hi, tags):
    c = [p for p in P['problems'] if p.get('rating') and lo <= p['rating'] <= hi and p['contestId'] >= 1700 and f"cf{p['contestId']}{p['index']}" not in seen
         and '*special' not in p['tags'] and 'interactive' not in set(p['tags']) - set(tags) and set(tags) & set(p['tags'])]
    p = max(c, key=lambda p: stats.get((p['contestId'], p['index']), 0))
    seen.add(f"cf{p['contestId']}{p['index']}")
    return {'k': f"cf{p['contestId']}{p['index']}", 't': f"Codeforces {p['contestId']}{p['index']} · {p['name']}", 'r': p['rating'], 'm': 60,
            'u': f"https://codeforces.com/problemset/problem/{p['contestId']}/{p['index']}"}

def cses(i, mins):
    it = {'k': f'cses{i}', 't': f'CSES · {NAME[i]}', 'u': f'https://cses.fi/problemset/task/{i}', 'm': mins}
    if i in CSES_TECH:
        it['x'], xd = CSES_TECH[i]
        if xd: it['xd'] = xd
    return it
def sheet(x):
    it = {'k': x['k'], 't': 'LeetCode · ' + title(x) if x['k'].startswith('lcp:') else 'Sheet · ' + title(x), 'u': x['u'], 'm': x['min']}
    if x.get('n'): it['n'] = x['n']
    if x['k'] in SHEET_TECH: it['x'] = SHEET_TECH[x['k']]
    return it

CP_EVERY, CF_EVERY, VC_EVERY = 20, 5, 25
LCPS = 'https://leetcode.com/problemset/'
jobs = list(IV.JOB) + list(IV.JOB_LATE)
units, n, since_cp, since_vc, cps, vcs, window = [], 0, 0, None, 0, 0, []
def contest(done_units):
    global vcs
    vcs += 1
    if vcs <= 2 or done_units < 3:
        t, u = 'Virtual contest: a Codeforces Div 3 you have not seen (2 h), then upsolve the first problem you missed', 'https://codeforces.com/contests'
    elif vcs % 2:
        t, u = 'Virtual contest: a Codeforces Div 2 you have not seen (2 h), then upsolve the first problem you missed', 'https://codeforces.com/contests'
    else:
        t, u = 'Virtual contest: a past LeetCode Weekly (90 min), then upsolve what you missed', 'https://leetcode.com/contest/'
    return {'k': f'vc{vcs}', 't': t, 'u': u, 'm': 180, 'f': 1, 'vc': 1, 'n': 'Morning block only: it needs two unbroken hours. Enter how many you solved.'}
def checkpoint(name):
    global cps
    cps += 1
    sub = [{'k': f'ts{cps}', 't': f'Timed set, out loud: 3 unseen LeetCode problems (2 medium, 1 hard) from topics you have finished, 75 minutes', 'u': LCPS, 'm': 75, 'f': 1,
            'n': 'Morning block. Say what you have tried and what you are weighing while you are still stuck. Plain editor, test by hand before you run.'}]
    if jobs:
        j = jobs.pop(0); sub.append({'k': j['k'], 't': 'Job prep · ' + j['t'], **({'u': j['u']} if j.get('u') else {}), **({'n': j['n']} if j.get('n') else {}), 'm': 45})
    return {'cp': cps, 'prev': [x['k'] for x in window], 'sub': sub}
for ui, (name, mins, (lo, hi), segs) in enumerate(UNITS):
    items, probs = [], []
    for sid, label, cs, tags in segs:
        for it in [cses(i, mins) for i in cs] + [sheet(x) for x in gaps.pop(sid, [])]:
            it['s'] = label; items.append(it); probs.append(it); window.append(it)
            n += 1; since_cp += 1
            if since_vc is not None: since_vc += 1
            if n % CF_EVERY == 0:
                items.append({**cf_pick(lo, hi, tags), 's': label})
            if since_cp == CP_EVERY:
                items.append({**checkpoint(name), 's': label}); since_cp, window = 0, []
            if since_vc == VC_EVERY:
                items.append({**contest(ui), 's': label}); since_vc = 0
    # Unit check: three problems from the harder two thirds, solved cold.
    pool = sorted(probs, key=lambda x: x['m'])[len(probs) // 3:]
    for x in random.Random(ui).sample(pool, min(3, len(pool))):
        items.append({'k': 'uc:' + x['k'], 't': 'Unit check, from a blank file · ' + x['t'].split(' · ', 1)[1], 'u': x['u'], 'm': 20, 's': 'Unit check'})
    if ui == 1: since_vc = VC_EVERY - 1  # contests start as unit 2 closes
    units.append({'name': name, 'cf': f'{lo}–{hi}', 'items': items})
assert not gaps, gaps.keys()

# ---- Design track: HLD and LLD 3:2, an AI coding drill after every 8, then a second pass with follow-ups and mocks ----
AI = ['find and fix one open bug', 'add one small feature end to end', 'write tests for a module that has none', 'find the slow path and speed it up',
      'ask the assistant to plant 3 subtle bugs in a file you have not read, then find them', 'review a change the assistant wrote and list what you would reject']
hld, lld, design, ai = list(IV.HLD), list(IV.LLD), [], 0
while hld or lld:
    for q in (hld, hld, lld, hld, lld):
        q = q or hld or lld
        if not q: break
        x = q.pop(0); design.append({'k': x['k'], 't': x['t'], **({'u': x['u']} if x.get('u') else {}), **({'n': x['n']} if x.get('n') else {}), 'm': 90})
        if len(design) % 9 == 8 and ai < len(AI):
            design.append({'k': f'ai{ai + 1}', 't': f'AI coding drill (60 min): in an open-source repo you have never read (2–5k lines), with an AI assistant, {AI[ai]}', 'm': 60,
                           'n': 'Explain every line the assistant wrote before you accept it. Reject at least one suggestion and say why.'}); ai += 1
FOLLOW = 'From memory, 45 minutes. Then defend it: a node dies, traffic grows 10x, a second region is added, the bill must halve.'
second = [{'k': 'dz2:' + x['k'][3:], 't': 'Second pass · ' + x['t'].split(' · ')[0].replace('Case: ', ''), 'n': FOLLOW, 'm': 75} for x in IV.HLD if x['t'].startswith('Case')]
for i, x in enumerate(second):
    design.append(x)
    if i % 5 == 4: design.append({'k': f'dmock{i // 5 + 1}', 't': 'Design mock (45 min) with a peer or a paid interviewer: they pick the case and push on it', 'm': 60, 'f': 1})

GATES = ['Units 1–9 done, with every sheet gap',
         '7 of 10 random Codeforces 1600s solved alone, 45 minutes each',
         '8 of 10 unseen LeetCode hards solved in 40 minutes each, accepted on the first or second submit',
         'Any design case in 45 minutes, then defended through failures, 10x traffic and a second region',
         'A 90-minute machine coding task finished in 60, with tests and no data races',
         'One AI coding drill where you caught a wrong suggestion and could explain every line',
         'Behavioural stories written and practised out loud',
         'Two mocks with an experienced interviewer that ended in "hire"']
data = {'start': START, 'away': AWAY, 'units': units, 'design': design, 'gates': GATES}
html = open('flow.html').read().replace('/*DATA*/null', json.dumps(data, ensure_ascii=False))
open('../../public/cp/index.html', 'w').write(html)
prob = lambda u: [x for x in u['items'] if 'k' in x and x['k'].startswith(('cses', 'lcp:', 'tuf:'))]
for i, u in enumerate(units):
    ks = prob(u)
    print(f"{i + 1:2} {u['name']:40} cses {sum(x['k'].startswith('cses') for x in ks):3}  sheet {sum(not x['k'].startswith('cses') for x in ks):3}  "
          f"cf {sum(x.get('k', '').startswith('cf') for x in u['items']):2}  min {sum(x.get('m', 0) for x in u['items']) // 60:3} h")
print(sum(len(prob(u)) for u in units), 'problems,', cps, 'checkpoints,', vcs, 'contests,', len(design), 'design items,', len(html) // 1024, 'KB')
