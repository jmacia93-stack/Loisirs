"""Génère les voix (piper) et assemble app/src/main/assets/index.html depuis web/template.html."""
import json, os, re, subprocess, base64, hashlib
WEB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = os.path.join(os.path.dirname(WEB), 'app', 'src', 'main', 'assets', 'index.html')
PIPER = os.environ.get('PIPER', '/tmp/piper/piper')
VOICES = {'es': ('/tmp/v_voice-es-carlfm-x-low/es-carlfm-x-low.onnx', '1.12'),
          'fr': ('/tmp/v_voice-fr-siwis-medium/fr-siwis-medium.onnx', '1.08')}
CACHE = '/tmp/tictac_clips'; os.makedirs(CACHE, exist_ok=True)

NUMF = ['', 'un', 'deux', 'trois', 'quatre', 'cinq', 'six', 'sept', 'huit', 'neuf', 'dix', 'onze', 'douze']
NUME = ['', 'uno', 'dos', 'tres', 'cuatro', 'cinco', 'seis', 'siete', 'ocho', 'nueve', 'diez', 'once', 'doce']
HF = ['', 'une', 'deux', 'trois', 'quatre', 'cinq', 'six', 'sept', 'huit', 'neuf', 'dix', 'onze', 'douze']
HE = ['', 'la una', 'las dos', 'las tres', 'las cuatro', 'las cinco', 'las seis', 'las siete', 'las ocho', 'las nueve', 'las diez', 'las once', 'las doce']
MF = {5: 'cinq', 10: 'dix', 20: 'vingt', 25: 'vingt-cinq', 35: 'trente-cinq', 40: 'quarante', 45: 'quarante-cinq', 50: 'cinquante', 55: 'cinquante-cinq'}
ME = {5: 'cinco', 10: 'diez', 15: 'cuarto', 20: 'veinte', 25: 'veinticinco', 30: 'media'}

def time_fr(h, m):
    base = f"Il est {HF[h]} heure" + ('' if h == 1 else 's')
    if m == 0: return base + '.'
    if m == 15: return base + ' et quart.'
    if m == 30: return base + ' et demie.'
    return f"{base} {MF[m]}."

def time_es(h, m):
    if m <= 30:
        hh = HE[h]; verb = 'Es' if h == 1 else 'Son'
        if m == 0: return f"{verb} {hh} en punto."
        return f"{verb} {hh} y {ME[m]}."
    n = h % 12 + 1; hh = HE[n]; verb = 'Es' if n == 1 else 'Son'
    return f"{verb} {hh} menos {ME[60 - m]}."

PH = {
 'fr': {'welcome': "Bonjour ! Choisis un jeu.", 'p0': "Bravo !", 'p1': "Super !", 'p2': "Génial !", 'p3': "Bien joué !", 'p4': "Youpi !",
        'again': "Essaie encore !", 'read': "Quelle heure est-il ?", 'find': "Trouve l'horloge qui montre :", 'set': "Mets les aiguilles sur :",
        'hint': "La petite aiguille rouge montre les heures. La grande aiguille bleue montre les minutes.",
        'nums': "Touche les nombres dans l'ordre, de un à douze.", 'missing': "Quel nombre manque sur l'horloge ?",
        'count': "Combien y en a-t-il ?", 'more': "Où y en a-t-il le plus ?", 'total': "Combien y en a-t-il en tout ?",
        'free': "Bouge les aiguilles avec ton doigt, et écoute l'heure !"},
 'es': {'welcome': "¡Hola! Elige un juego.", 'p0': "¡Bravo!", 'p1': "¡Muy bien!", 'p2': "¡Genial!", 'p3': "¡Fenomenal!", 'p4': "¡Bien hecho!",
        'again': "¡Inténtalo otra vez!", 'read': "¿Qué hora es?", 'find': "Busca el reloj que marca:", 'set': "Pon las agujas en:",
        'hint': "La aguja pequeña roja marca las horas. La aguja grande azul marca los minutos.",
        'nums': "Toca los números en orden, del uno al doce.", 'missing': "¿Qué número falta en el reloj?",
        'count': "¿Cuántos hay?", 'more': "¿Dónde hay más?", 'total': "¿Cuántos hay en total?",
        'free': "¡Mueve las agujas con el dedo y escucha la hora!"}}

def items(l):
    out = {('p:' + k): v for k, v in PH[l].items()}
    for n in range(1, 13):
        out[f'n:{n}'] = (NUMF if l == 'fr' else NUME)[n]
        for m in range(0, 60, 5):
            out[f't:{n}:{m}'] = (time_fr if l == 'fr' else time_es)(n, m)
    return out

FILTER = ('silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,'
          'areverse,apad=pad_dur=0.12,loudnorm=I=-16:TP=-1.5')
clips = {}
for l in ('fr', 'es'):
    it = items(l); m, ls = VOICES[l]
    key = lambda t: hashlib.md5((l + '|' + t).encode()).hexdigest()
    todo = sorted({t for t in it.values() if not os.path.exists(f'{CACHE}/{key(t)}.mp3')})
    if todo:
        inp = '\n'.join(json.dumps({'text': t, 'output_file': f'{CACHE}/{key(t)}.wav'}, ensure_ascii=False) for t in todo)
        subprocess.run([PIPER, '-q', '-m', m, '--json-input', '--length_scale', ls], input=inp.encode(), check=True, stderr=subprocess.DEVNULL)
        for t in todo:
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{CACHE}/{key(t)}.wav', '-af', FILTER, '-ar', '22050', '-ac', '1', '-b:a', '40k', f'{CACHE}/{key(t)}.mp3'], check=True)
    clips[l] = {k: 'data:audio/mpeg;base64,' + base64.b64encode(open(f'{CACHE}/{key(t)}.mp3', 'rb').read()).decode() for k, t in it.items()}
html = open(os.path.join(WEB, 'template.html'), encoding='utf8').read().replace('__CLIPS__', json.dumps(clips, ensure_ascii=False))
open(APP, 'w', encoding='utf8').write(html)
print(sum(len(v) for v in clips.values()), 'clips ->', APP, os.path.getsize(APP) // 1024, 'KB')
