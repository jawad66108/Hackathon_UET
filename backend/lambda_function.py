"""FeedFour • Python 3 Lambda, no dependencies or persistent user state."""
import base64
import json
import os
import urllib.request
import urllib.error

TOPICS = "sports education media_entertainment war_conflict politics ai_tech cooking health finance travel gaming science fashion crime climate".split()
IMAGES = {k: [k.split('_')[0] + '1.jpg'] for k in TOPICS}
IMAGES['sports'].append('sports2.jpg')
IMAGES['ai_tech'].append('ai2.jpg')
FILES = sum(IMAGES.values(), [])
IDS = [f'p{i:02}' for i in range(1, 21)]
TYPES = ['article', 'short', 'image']
WEIGHTS = {
    'dwell_time': [1.08, .99, .81], 'scroll_past': [-.2]*3,
    'read_more': [.91, .7, .56], 'like': [.5]*3, 'share': [.8, .96, .72],
    'comment': [.6]*3, 'skip': [-.7]*3
}
TRENDS = {'climate_summit': ('climate', .90), 'election_debate': ('politics', .80),
          'champions_league': ('sports', .85), 'ai_breakthrough': ('ai_tech', .95)}
SYSTEM = 'You are the content candidate generator for FeedFour, a personalized feed demo. Reply with ONE JSON object and nothing else: no Markdown, no explanations. Use exactly this structure: {"candidates": [{"title": "...", "summary": "...", "category": "ai_tech", "content_type": "article", "engagement_prior": 0.85, "freshness": 0.90}]}. You only write candidate posts. You never rank them, never decide what a user should see first, and never add other keys.'
USER = "Generate exactly 20 candidate posts. Field rules: title is a realistic headline of at most 90 characters; summary is 1-2 sentences of at most 200 characters; category MUST be exactly one of: sports, education, media_entertainment, war_conflict, politics, ai_tech, cooking, health, finance, travel, gaming, science, fashion, crime, climate; content_type MUST be one of: article, short, image; engagement_prior is a number from 0 to 1 (simulated popularity, 1 = extremely popular); freshness is a number from 0 to 1 (1 = published minutes ago, 0 = oldest). Composition: exactly 4 posts in ai_tech, exactly 4 in sports, exactly 3 in politics, exactly 2 in climate, and 7 more posts in 7 different categories from the remaining eleven; use each content_type at least 5 times; spread engagement_prior and freshness widely. Content rules: no video, no image URLs or file names, no real people's names, family-friendly and non-graphic even for war_conflict and crime. Return only the JSON object."

class BadInput(ValueError):
    pass


def reject_constant(value):
    raise ValueError('Invalid number')


def check_strings(value):
    stack = [value]
    while stack:
        x = stack.pop()
        if isinstance(x, str) and len(x) > 200:
            raise BadInput('Strings must be at most 200 characters')
        if isinstance(x, dict):
            stack.extend(x.keys())
            stack.extend(x.values())
        elif isinstance(x, list):
            stack.extend(x)


def parse_event(event):
    try:
        body = event['body']
        data = base64.b64decode(body, validate=True) if event.get('isBase64Encoded') else body.encode()
        if len(data) > 65536:
            raise BadInput('Request body exceeds 64 KB')
        obj = json.loads(data.decode(), parse_constant=reject_constant)
        if not isinstance(obj, dict):
            raise ValueError()
        return obj
    except BadInput:
        raise
    except (ValueError, TypeError, KeyError, AttributeError, RecursionError):
        raise BadInput('Request body must be a JSON object')


def validate(obj):
    if obj.get('action') not in ('rank', 'initial'):
        raise BadInput('Invalid action')
    for key, limit in [('interests', 15), ('signals', 50), ('trends', 4)]:
        items = obj.get(key, [])
        if not isinstance(items, list) or len(items) > limit:
            raise BadInput(f'{key} must be an array of at most {limit} items')
        for item in items:
            if key == 'signals':
                if not isinstance(item, dict):
                    raise BadInput('Invalid signal object')
                for field, allowed in [('topic', TOPICS), ('signal', WEIGHTS), ('content_type', TYPES)]:
                    if not isinstance(item.get(field), str) or item[field] not in allowed:
                        raise BadInput('Invalid ' + field + ' in signals')
            else:
                allowed = TOPICS if key == 'interests' else TRENDS
                if not isinstance(item, str) or item not in allowed:
                    label = 'topic' if key == 'interests' else 'trend'
                    raise BadInput(f'Invalid {label} in {key}: {str(item)[:80]}')
        obj[key] = items if key == 'signals' else list(dict.fromkeys(items))
    check_strings({k: v for k, v in obj.items() if k != 'candidate_pool'})


def usable(pool):
    counts = [sum(c['category'] == k for c in pool) for k in TOPICS]
    return sum(min(3, n) for n in counts) >= 8


def clean_item(c, generated):
    if not isinstance(c, dict) or c.get('category') not in TOPICS or c.get('content_type') not in TYPES:
        return None
    out = {k: c[k] for k in ('category', 'content_type')}
    for k, limit in [('title', 90), ('summary', 200)]:
        v = c.get(k)
        if not isinstance(v, str) or not v.strip() or (not generated and len(v) > limit):
            return None
        out[k] = v.strip()[:limit]
    for k in ('engagement_prior', 'freshness'):
        v = c.get(k)
        if type(v) not in (int, float) or not -float('inf') < v < float('inf'):
            return None
        if not generated and not 0 <= v <= 1:
            return None
        out[k] = round(max(0, min(1, v)), 2)
    return out


def validate_pool(pool):
    prefix = 'Invalid candidate_pool: '
    if not isinstance(pool, list) or not 8 <= len(pool) <= 20:
        raise BadInput(prefix + 'expected 8 to 20 candidates')
    seen = set()
    for c in pool:
        if not clean_item(c, False) or c.get('image') not in FILES:
            raise BadInput(prefix + 'invalid candidate fields or image')
        if c.get('id') not in IDS or c['id'] in seen:
            raise BadInput(prefix + 'invalid or duplicate id')
        seen.add(c['id'])
    if not usable(pool):
        raise BadInput(prefix + 'too few categories to fill eight slots')
    try:
        check_strings(pool)
    except BadInput as exc:
        raise BadInput(prefix + str(exc))


def generate_pool():
    key = os.environ.get('GROQ_API_KEY')
    if not key:
        raise ValueError('Missing key')
    payload = dict(model='openai/gpt-oss-20b', temperature=.8, max_completion_tokens=4000,
                   reasoning_effort='low', response_format={'type': 'json_object'},
                   messages=[{'role': 'system', 'content': SYSTEM}, {'role': 'user', 'content': USER}])
    req = urllib.request.Request('https://api.groq.com/openai/v1/chat/completions',
        data=json.dumps(payload).encode(), headers={'Authorization': 'Bearer ' + key,
        'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'})
    print('groq_call')
    with urllib.request.urlopen(req, timeout=20) as response:
        content = json.load(response)['choices'][0]['message']['content'].strip()
    if content.startswith('```'):
        content = content[3:].strip()
        if content[:4].lower() == 'json':
            content = content[4:]
        content = content.rstrip('`').strip()
    candidates = json.loads(content)['candidates']
    if not isinstance(candidates, list):
        raise ValueError('Expected list')
    pool, counts = [], dict.fromkeys(TOPICS, 0)
    for item in candidates:
        c = clean_item(item, True)
        if c:
            k = c['category']
            c.update(id=IDS[len(pool)], image=IMAGES[k][counts[k] % len(IMAGES[k])])
            counts[k] += 1
            pool.append(c)
            if len(pool) == 20:
                break
    if not usable(pool):
        raise ValueError('Unusable pool')
    return pool


def recommend(obj, pool):
    raw = dict.fromkeys(TOPICS, 0)
    for s in obj['signals']:
        raw[s['topic']] += WEIGHTS[s['signal']][TYPES.index(s['content_type'])]
    scale = max(1, max(map(abs, raw.values())))
    selected = {TRENDS[t][0]: t for t in obj['trends']}
    strength = {k: TRENDS[selected[k]][1] if k in selected else 0 for k in TOPICS}
    profile = {k: min(1, max(0, .25 + .25*raw[k]/scale + .35*(k in obj['interests'])
                           + .3*strength[k])) for k in TOPICS}

    def score(c, explore):
        k = c['category']
        match = 1 - profile[k] if explore else profile[k]
        base = .55*match + .10*c['freshness']
        if selected and not explore:
            return base + .25*c['engagement_prior'] + .1*strength[k]
        return base + .35*c['engagement_prior']

    def rank(explore):
        remaining = {c['id']: c for c in pool}
        counts, result = dict.fromkeys(TOPICS, 0), []
        while len(result) < 8:
            options = []
            for pid, c in remaining.items():
                n = counts[c['category']]
                if n < 3:
                    effective = score(c, explore) * (.7 if n == 2 else 1)
                    options.append((-round(effective, 14), pid, effective))
            _, pid, effective = min(options)
            c = remaining.pop(pid)
            k = c['category']
            counts[k] += 1
            if counts[k] == 3:
                reason = f'down-ranked: 3rd {k} item'
            elif explore:
                reason = 'explore: outside your usual topics'
            elif k in selected:
                reason = 'trend match: ' + selected[k]
            elif k in obj['interests']:
                reason = 'matches your interests'
            elif raw[k] > 0:
                reason = 'learned from your behavior'
            else:
                reason = 'popular right now'
            item = {f: c[f] for f in ('id','title','summary','category','content_type','image')}
            result.append(dict(item, rank=len(result)+1, score=round(effective, 4), rank_reason=reason))
        return result

    feed = rank(False)
    return dict(feed=feed, explore=rank(True), profile={k: round(v, 2) for k,v in profile.items()},
                diversity=dict(categories_used=len({c['category'] for c in feed}), max_per_category=3),
                pool_size=len(pool), candidate_pool=pool)


def reply(code, data):
    return {'statusCode': code, 'headers': {'Content-Type': 'application/json'},
            'body': json.dumps(data, allow_nan=False)}


def lambda_handler(event, context):
    try:
        obj = parse_event(event)
        validate(obj)
        pool = obj.get('candidate_pool', [])
        if obj['action'] == 'initial' or pool == []:
            try:
                pool = generate_pool()
            except Exception as exc:
                print('AI failure', type(exc).__name__, getattr(exc, 'code', ''))
                return reply(500, {'error': 'AI service temporarily unavailable'})
        else:
            validate_pool(pool)
        return reply(200, recommend(obj, pool))
    except BadInput as exc:
        return reply(400, {'error': str(exc)})
    except Exception:
        return reply(500, {'error': 'Server error'})
