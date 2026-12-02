"""Génère les voix (piper) et assemble app/src/main/assets/index.html depuis web/template.html."""
import json, os, re, subprocess, base64, hashlib, sys
WEB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = os.path.join(os.path.dirname(WEB), 'app', 'src', 'main', 'assets', 'index.html')
PIPER = os.environ.get('PIPER', '/tmp/piper/piper')
VOICES = {'es': ('/tmp/v_voice-es-carlfm-x-low/es-carlfm-x-low.onnx', '1.12'),
          'fr': ('/tmp/v_voice-fr-siwis-medium/fr-siwis-medium.onnx', '1.08')}
CACHE = '/tmp/brum_clips'; os.makedirs(CACHE, exist_ok=True)
tpl = os.path.join(WEB, 'template.html')
subprocess.run(['node', os.path.join(WEB, 'tools', 'enum.js'), tpl, '/tmp/brum_phrases.json'], check=True)
P = json.load(open('/tmp/brum_phrases.json'))
FILTER = ('silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,'
          'areverse,apad=pad_dur=0.12,loudnorm=I=-16:TP=-1.5')
clips = {}
for l, phr in P.items():
    m, ls = VOICES[l]
    key = lambda t: hashlib.md5((l + '|' + t).encode()).hexdigest()
    todo = [t for t in phr if not os.path.exists(f'{CACHE}/{key(t)}.mp3')]
    if todo:
        inp = '\n'.join(json.dumps({'text': re.sub(r'[👆]', '', t), 'output_file': f'{CACHE}/{key(t)}.wav'}, ensure_ascii=False) for t in todo)
        subprocess.run([PIPER, '-q', '-m', m, '--json-input', '--length_scale', ls], input=inp.encode(), check=True, stderr=subprocess.DEVNULL)
        for t in todo:
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{CACHE}/{key(t)}.wav', '-af', FILTER, '-ar', '22050', '-ac', '1', '-b:a', '40k', f'{CACHE}/{key(t)}.mp3'], check=True)
    clips[l] = {t: 'data:audio/mpeg;base64,' + base64.b64encode(open(f'{CACHE}/{key(t)}.mp3', 'rb').read()).decode() for t in phr}
html = open(tpl, encoding='utf8').read().replace('__CLIPS__', json.dumps(clips, ensure_ascii=False))
open(APP, 'w', encoding='utf8').write(html)
print(sum(len(v) for v in clips.values()), 'clips ->', APP, os.path.getsize(APP) // 1024, 'KB')
