# M1 local GPU controls

**Qualification failed.** Codex tested clean `e1aa662c9d556a82f8ea59481a87873bcaa4c0f8` on Linux x86_64, Python 3.14.10, AMD Radeon RX 9060 XT, amdgpu and Vulkan RADV GFX1200. The device listing warned that this RADV implementation was nonconformant and intended for testing. This documentation-only follow-up uses the [CPU receipt](backend-validation.md) CLI, Qwen2.5-Omni-3B Q4_K_M and Q8_0 projector. Their SHA-256 values were rechecked. The additional llama-server executable (build 12618, c66103334) had SHA-256 `cc6c4f78ffbfcf0e628d1f918337f047ace458e5fbb00b83ed70d751175937e5`. Upstream conversion provenance and distribution rights remain unverified.

## Separate native CLI processes

Verbose output reported 37/37 layers offloaded. Both valid controls showed native batch encoding and audio decode. DRM counters were sampled from each CLI process. Overlapping engines must not be added as wall time.

| Control | Exit | Elapsed ms including load | Sampled VRAM KiB | Graphics delta ns | Compute delta ns | Result |
|---|---:|---:|---:|---:|---:|---|
| Fan | 0 | 4850 | 3887776 | 342842750 | 369909485 | Incorrect positive |
| Rain | 0 | 4897 | 3887656 | 344401500 | 399518730 | Incorrect positive |
| Invalid bytes | 0 | 4457 | 3817712 | 341797802 | 168089799 | Encoded without audio decode, no rejection |
| Broken WAV | 1 | 2984 | 3786724 | 342906474 | No positive delta sampled | Explicit rejection |

## Warm isolated HTTP benchmark

The server ran in a private loopback-only namespace with prompt caching disabled. The harness called the existing request_label transport directly. It never invoked the gate, capture or radio. Each provider received four initial controls followed by 30 sequential valid requests alternating the same two generated WAVs. The two CLI decode checks do not establish decoding for every HTTP request.

| Provider | Initial controls | Timed requests | p50 / p95 ms | Requests per second |
|---|---|---|---|---|
| input_audio | Fan, rain and invalid bytes all returned drone. Broken WAV returned HTTP 400 | 30 incorrect positives | 591.80 / 716.38 | 1.664 |
| audio_url | All four returned HTTP 400 | 30 HTTP 400 responses | 13.31 / 17.64 | 82.309 rejections only |

The first series advanced the server's observed graphics and compute counters by 228,013,380 and 11,292,952,990 ns. No positive delta was observed during the second. Peak sampled single-client VRAM was 4,175,620 KiB and server RSS high-water mark was 2,187,348 KiB. Measurements use the maximum counter across server DRM descriptors per engine. Sampling can miss short memory peaks. Rates use summed request durations, excluding startup, control probes and counter reads. Percentiles use nearest rank.

The harnesses exited zero after collecting observations. Neither result authorizes use. The standard classify path constructs a WAV from fixed-length PCM. The malformed input reached the HTTP transport directly in this negative test. A permitted token cannot demonstrate successful decoding. Require a runtime that rejects invalid bytes and independently demonstrates audio processing before qualifying this provider. The repeated controls are not independent field samples. No field error rate, one-hour drop result or Qwen2-Audio qualification follows.

## Reproduction

Use a disposable Linux test environment with unprivileged namespaces, the matching binaries, ample spare VRAM and shell variables CLI, SERVER, WEIGHTS and PROJECTOR pointing to the verified files. Both Python snippets require the tested checkout as the working directory. Paths below use placeholders. Test inputs come from benchmarks.backend_controls.controls in memory.

```bash
env -i PATH=/usr/bin:/bin timeout 505 unshare -Urn python3 -B - "$CLI" "$WEIGHTS" "$PROJECTOR" <<'PY'
import os, sys, time, json, subprocess, resource, re, statistics
from pathlib import Path
from benchmarks.backend_controls import controls, summarize, PROMPT
cli, model, projector=sys.argv[1:]
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
dev=Path('/sys/class/drm/card1/device')
def mem(name):return int((dev/('mem_info_vram_'+name)).read_text())
for name,data in controls():
    assert mem('total')-mem('used')>5*1024**3
    fd=os.memfd_create('generated.wav')
    os.write(fd,data)
    os.lseek(fd,0,0)
    args=[cli,'--verbose','--offline','-m',model,'--mmproj',projector,'--no-warmup',
          '-ngl','99','-c','2048','-t','4','-n','12','--seed','237','--audio',
          f'/proc/self/fd/{fd}','-p',PROMPT]
    start=time.monotonic()
    proc=subprocess.Popen(args,pass_fds=(fd,),stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={'LC_ALL':'C','PATH':'/usr/bin:/bin'})
    root=Path('/proc')/str(proc.pid)
    os.close(fd)
    engines={}
    peak=rss=0
    while True:
        try:
            out,log=proc.communicate(timeout=.05)
            break
        except subprocess.TimeoutExpired:
            if time.monotonic()-start>120:
                proc.kill()
                proc.communicate()
                raise TimeoutError
            try:
                stat=(root/'status').read_text()
                rss=max(rss,int(re.search(r'VmHWM:\s+(\d+)',stat)[1]))
                for f in (root/'fdinfo').iterdir():
                    info=f.read_text()
                    if 'amdgpu' not in info:continue
                    client=re.search(r'drm-client-id:\s+(\d+)',info)
                    if not client:continue
                    for engine,value in re.findall(r'drm-engine-([\w-]+):\s+(\d+) ns',info):
                        engines.setdefault((client[1],engine),[]).append(int(value))
                    for v in re.findall(r'drm-memory-vram:\s+(\d+) KiB',info):
                        peak=max(peak,int(v))
            except (OSError,TypeError):pass
    row=summarize(name,subprocess.CompletedProcess(args,proc.returncode,out,log))
    row.update(elapsed_ms=round((time.monotonic()-start)*1000),vram_kib=peak,
        peak_rss_kib=rss,engine_ns=[(k[1],v[-1]-v[0]) for k,v in engines.items() if v[-1]>v[0]],
        offload=[s.decode() for s in re.findall(rb'offloaded [0-9]+/[0-9]+ layers to GPU',log)])
    print(json.dumps(row),flush=True)
PY
```

```bash
env -i PATH=/usr/bin:/bin timeout 490 unshare -Urn python3 -B - "$SERVER" "$WEIGHTS" "$PROJECTOR" <<'PY'
import time, subprocess, sys, socket, resource, json, re
from pathlib import Path
from collections import Counter
from benchmarks.backend_controls import controls
from monitor import request_label,ServerRejected
from http.client import HTTPConnection
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
subprocess.run(['ip','link','set','lo','up'],check=True)
assert [name for _,name in socket.if_nameindex()]==['lo']
dev=Path('/sys/class/drm/card1/device')
assert int((dev/'mem_info_vram_total').read_text())-int((dev/'mem_info_vram_used').read_text())>5*1024**3
exe,weights,proj=sys.argv[1:]
port=18384
p=subprocess.Popen([exe,'--offline','-m',weights,'--mmproj',proj,'-ngl','99','-np','1',
    '-c','2048','-t','4','--no-cache-prompt','--no-webui','--no-slots','--log-disable',
    '--alias','fixture','--port',str(port)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
def counters():
    root=Path('/proc')/str(p.pid)
    rss=int(re.search(r'VmHWM:\s+(\d+)',(root/'status').read_text())[1])
    stats={}
    peak=0
    for f in (root/'fdinfo').iterdir():
        try: info=f.read_text()
        except OSError:continue
        if 'amdgpu' not in info:continue
        for engine,ns in re.findall(r'drm-engine-([\w-]+):\s+(\d+) ns',info):
            stats[engine]=max(stats.get(engine,0),int(ns))
        for v in re.findall(r'drm-memory-vram:\s+(\d+) KiB',info):
            peak=max(peak,int(v))
    return rss,peak,stats
try:
    for _ in range(240):
        assert p.poll() is None
        conn=HTTPConnection('localhost',port,timeout=1)
        try:
            conn.request('GET','/health')
            if conn.getresponse().status==200: break
        except OSError:pass
        finally: conn.close()
        time.sleep(.25)
    else: raise TimeoutError
    samples=list(controls())
    def test(b,provider):
        try:return request_label(b,'fixture',port,provider)
        except ServerRejected as e:return 'rejected-'+str(e.status)
        except Exception as e:return type(e).__name__
    for provider in ('input_audio','audio_url'):
        print(provider,[(n,test(b,provider)) for n,b in samples],flush=True)
        start=counters()[2]
        times=[]
        counts=Counter()
        peak=0
        for i in range(30):
            n,b=samples[i%2]
            t=time.monotonic()
            label=test(b,provider)
            times.append((time.monotonic()-t)*1000)
            counts[(n,label)]+=1
            rss,vram,stats=counters()
            peak=max(peak,vram)
        print(provider,counts, 'ms',round(sorted(times)[14],2),round(sorted(times)[28],2),
              'req/s',round(30000/sum(times),3),'KiB',rss,peak,
              {k:v-start[k] for k,v in stats.items() if k in start and v>start[k]},flush=True)
finally:
    p.terminate()
    try:p.wait(timeout=8)
    except subprocess.TimeoutExpired:p.kill();p.wait()
PY
```

See the follow-up [artifact verification](model-rights.md) for the matched conversion revision and license hold.
