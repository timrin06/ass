"""Prepare short narration clips for the first problem from the supplied transcript."""
from pathlib import Path
import asyncio, json, re
import edge_tts

ROOT = Path(__file__).resolve().parent
VOICE = 'ru-RU-DmitryNeural'
BOUNDARIES = [(321,380,321,'Условие: граф и таблица'), (380,426,380,'Как читать таблицу'), (426,501,437,'Считаем дороги'), (501,533,501,'Ищем отличающиеся вершины'), (533,554,535,'Определяем пункт Г'), (554,577,555,'Определяем пункт В'), (577,595,577,'Находим длину дороги')]

async def render(text, target):
    for attempt in range(4):
        tmp = target.with_suffix('.tmp')
        try:
            await asyncio.wait_for(edge_tts.Communicate(text, VOICE).save(str(tmp)), timeout=45)
            if tmp.stat().st_size < 1000: raise ValueError('Empty speech file')
            tmp.replace(target)
            return
        except Exception:
            tmp.unlink(missing_ok=True)
            if attempt == 3: raise
            await asyncio.sleep((attempt+1)*2)

async def main():
    source = json.loads((ROOT/'lesson.json').read_text(encoding='utf-8'))
    output = ROOT/'neural_audio'
    output.mkdir(exist_ok=True)
    clips = []
    for slide, (start, end, image, title) in enumerate(BOUNDARIES):
        entries=[entry for entry in source if start <= entry['time'] < end]
        text=' '.join(entry['text'].strip() for entry in entries if entry['text'].strip())
        if not text: continue
        filename = f'{len(clips)+1:03}.mp3'
        clips.append({'slide':slide,'time':start,'text':text,'audio':f'neural_audio/{filename}'})
    payload={'voice':VOICE,'slides':[{'start':a,'end':b,'image':c,'title':d} for a,b,c,d in BOUNDARIES], 'clips':clips}
    (ROOT/'neural_lesson.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8')
    print(f'Готовим {len(clips)} фрагментов', flush=True)
    for n, clip in enumerate(clips, 1):
        target=ROOT/clip['audio']
        if not target.exists() or target.stat().st_size<1000:
            await render(clip['text'], target)
        print(f'{n}/{len(clips)}', flush=True)
    print('Аудио подготовлено', flush=True)

if __name__ == '__main__': asyncio.run(main())
