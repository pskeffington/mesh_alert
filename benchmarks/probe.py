"""Check a local audio endpoint before benchmarking. No radio or microphone."""
import argparse
import hashlib
import json
import subprocess
import wave

import lan
from monitor import AUDIO_PROVIDERS, SIZE, ServerRejected, _send_audio_request, classify


def probe(clips, model, port, provider, endpoint=None):
    """Bracket a broken WAV container with two distinct valid requests."""
    if provider not in AUDIO_PROVIDERS:
        raise ValueError('expected an audio endpoint provider')
    if len(clips) != 2 or clips[0] == clips[1]:
        raise ValueError('supply two distinct controls')
    first = classify(clips[0], model, port, provider, endpoint)
    try:
        # Exercise server-side rejection independently of local validation.
        _send_audio_request(b'INVALID!' + bytes(SIZE + 36), model, port, provider, endpoint)
    except ServerRejected as exc:
        if exc.status not in (400, 415, 422):
            raise
        rejection = exc.status
    else:
        raise ValueError('endpoint accepted invalid WAV')
    second = classify(clips[1], model, port, provider, endpoint)
    return dict(model=model, provider=provider, invalid_wav_status=rejection,
                labels=[first, second], distinct_decisions=first != second,
                pcm_sha256=[hashlib.sha256(clip).hexdigest() for clip in clips])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('wav', nargs=2)
    parser.add_argument('--model', default='Qwen/Qwen2-Audio-7B-Instruct')
    parser.add_argument('--provider', choices=AUDIO_PROVIDERS, default='input_audio')
    parser.add_argument('--port', type=int, default=8000)
    parser.add_argument('--revision', required=True)
    parser.add_argument('--runtime', required=True)
    lan.add_ai_options(parser)
    args = parser.parse_args()
    try:
        endpoint = lan.endpoint(args)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    if not 1 <= args.port <= 65535:
        parser.error('invalid port')
    clips = []
    for path in args.wav:
        with wave.open(path, 'rb') as stream:
            if stream.getparams()[:4] != (1, 2, 16000, 48000):
                parser.error('expected three seconds of mono 16 kHz PCM16')
            clips.append(stream.readframes(48000))
    result = probe(clips, args.model, args.port, args.provider, endpoint)
    result.update(transport='lan-tls' if endpoint else 'local', revision=args.revision, runtime=args.runtime,
                  commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip())
    print(json.dumps(result))


if __name__ == '__main__':
    main()
