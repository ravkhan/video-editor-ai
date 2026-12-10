import json, sys, urllib.request
T = 'وَيَقُولُ دَائِمًا: غَدًا... غَدًا أَتَصَدَّقُ، لَيْسَ الْآنَ. وَقَالَ صَلَّى اللهُ عَلَيْهِ وَسَلَّمَ: مَا نَقَصَتْ صَدَقَةٌ مِنْ مَالٍ.'
for arg in sys.argv[1:]:
    vid, name = arg.split(':')
    body = json.dumps({'text': T, 'model_id': 'eleven_multilingual_v2', 'language_code': 'ar', 'seed': 11,
        'voice_settings': {'stability': 0.55, 'similarity_boost': 0.85, 'style': 0.05, 'speed': 1.0}}).encode()
    req = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{vid}?output_format=mp3_44100_128', data=body, headers={'Content-Type': 'application/json'})
    try:
        open(f'proba-ar-{name}.mp3', 'wb').write(urllib.request.urlopen(req).read()); print(name, 'ok')
    except Exception as e:
        print(name, 'ERR', e.read()[:200] if hasattr(e, 'read') else e)
