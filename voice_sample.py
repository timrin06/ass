from pathlib import Path
import json, subprocess, sys, shutil, tempfile, wave
import imageio_ffmpeg
import piper_tts
from piper_tts.voice import PiperVoice

root = Path(__file__).parent
steps = json.loads((root / 'lesson.json').read_text(encoding='utf-8'))
sample = [x for x in steps if 321 <= x['time'] < 346]
text = ' '.join(x['text'] for x in sample)
wav = root / 'sample_voice.wav'
with tempfile.TemporaryDirectory(prefix='piper_data_', dir='G:\\') as tmp:
    data = Path(tmp) / 'espeak-ng-data'
    shutil.copytree(Path(piper_tts.__file__).parent / 'espeak-ng-data', data)
    voice = PiperVoice.load(str(root / 'voices' / 'ru_RU-irina-medium.onnx'), espeak_data_dir=data)
    with wave.open(str(wav), 'wb') as out:
        voice.synthesize_wav(text, out)
with wave.open(str(wav), 'rb') as recorded:
    duration = recorded.getnframes() / recorded.getframerate()
subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-y', '-ss', '321', '-i', str(root / 'original.mp4'), '-i', str(wav), '-t', str(duration), '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'libx264', '-preset', 'veryfast', '-c:a', 'aac', str(root / 'sample_dub.mp4')], check=True)
print('Создан пробный фрагмент. Временное совмещение, без проверки пословной синхронизации.')
