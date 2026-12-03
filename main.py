import glob, json, os, re
# Sweetheart: minimal offline companion; reply + remember only.
# Paths come from the harness env (process driver) or /input,/output (docker).
D = os.getenv('MAKEFUN_INPUT_DIR', '/input')
O = os.getenv('MAKEFUN_OUTPUT_DIR', '/output')

def words(s):
    return re.findall(r'[^\W_]+', s)

def is_name(w):
    return bool(w) and w[0].isupper() and w != 'I'

# One word from each mood's list (shortest of the list, to keep replies small).
PICK = {'happy': 'yay', 'sad': 'hug', 'tired': 'nap', 'anxious': 'calm',
        'angry': 'vent', 'excited': 'hype', 'lonely': 'alone', 'bored': 'game'}

inp = sorted(glob.glob(D + '/*.in'))[0]

data = json.load(open(inp, encoding='utf-8'))
name = data['name']
mood = data['mood']
hist = data.get('history', [])
msg = data['message']

msg_words = words(msg)
msg_lw = {w.lower() for w in msg_words if len(w) > 2}

# Names from user lines the message brings up (shared word of 3+ chars).
recalled = []
for h in hist:
    if h[:6] == 'user: ':
        lw = words(h[6:])
        if set(map(str.lower, lw)) & msg_lw:
            recalled += [w for w in lw if is_name(w)]
recalled = list(dict.fromkeys(recalled))

# Names in the message itself (for the remember list).
msg_names = list(dict.fromkeys(w for w in msg_words if is_name(w)))

# Last companion line, for the no-repeat rule.
last_comp = next((words(h[11:]) for h in reversed(hist) if h[:11] == 'companion: '), None)

mw = PICK[mood]
if recalled:
    reply = "Oh %s, %s! I'm listening. I remember %s." % (name, mw, ' '.join(recalled))
else:
    reply = "Oh %s, %s! I'm listening." % (name, mw)

if last_comp is not None and [w.lower() for w in words(reply)] == [w.lower() for w in last_comp]:
    reply += ' again'

remember = []
if msg_names:
    cur = ''
    for n in msg_names:
        if cur and len(cur) + 1 + len(n) > 95:
            remember.append(cur)
            cur = n
        else:
            cur = (cur + ' ' + n) if cur else n
    if cur:
        remember.append(cur)
    remember = remember[:10]

outp = O + '/' + inp.split('/')[-1][:-3] + '.out'
os.makedirs(O, exist_ok=True)

with open(outp, 'w', encoding='utf-8') as f:
    f.write(json.dumps({'reply': reply, 'remember': remember}, ensure_ascii=False) + '\n')
