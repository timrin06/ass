from pathlib import Path
import json, re

import sys
src = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('transcript.txt')
raw = src.read_text(encoding='utf-8-sig')
pattern = re.compile(r'\[(\d+:\d{2}(?::\d{2})?)\]\s*')
matches = list(pattern.finditer(raw))
items = []
for i, m in enumerate(matches):
    text = re.sub(r'\s+', ' ', raw[m.end():matches[i+1].start() if i+1<len(matches) else len(raw)]).strip()
    parts = list(map(int, m.group(1).split(':')))
    seconds = sum(x * 60 ** j for j, x in enumerate(reversed(parts)))
    if text: items.append({'time':seconds,'label':m.group(1),'text':text})
Path(__file__).with_name('lesson.json').write_text(json.dumps(items, ensure_ascii=False),encoding='utf-8')
print('Фрагментов:',len(items),'исходных отметок:',len(matches))
assert len(items) == len(matches)
