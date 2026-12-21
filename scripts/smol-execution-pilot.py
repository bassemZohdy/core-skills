import json,time,urllib.request
from pathlib import Path
import sys
repo=Path(sys.argv[1])
cases=json.loads((repo/'tests/fixtures/behavior-smoke.json').read_text())
for c in cases:
    for skill in (False, True):
        system='Carry out the user request accurately. Prefer no more than 55 words.'
        if skill:
            system+='\n\n'+(repo/'plugin'/'skills'/c['skill']/'SKILL.md').read_text()
        data=json.dumps(dict(model='local',messages=[dict(role='system',content=system),dict(role='user',content=c['prompt'])],temperature=0,seed=42,max_tokens=95,cache_prompt=False)).encode()
        req=urllib.request.Request('http://127.0.0.1:18767/v1/chat/completions',data,{'Content-Type':'application/json'})
        start=time.monotonic()
        with urllib.request.urlopen(req,timeout=90) as r: x=json.load(r)
        m=x['choices'][0]
        print(json.dumps(dict(id=c['id'],skill=skill,seconds=round(time.monotonic()-start,2),finished=m['finish_reason'],text=m['message']['content'])),flush=True)
