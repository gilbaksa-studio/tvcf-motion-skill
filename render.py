#!/usr/bin/env python3
"""python3 render.py scenes.json --check          stills + warnings (fast, do this first)
python3 render.py scenes.json out.mp4          full video   [--no-music] [--fps 30]"""
from __future__ import annotations
import sys,json,os,glob,base64,subprocess,tempfile,time,shutil
from pathlib import Path
for _s in(sys.stdout,sys.stderr):
    try:_s.reconfigure(encoding='utf-8',errors='replace')
    except Exception:pass
from multiprocessing import Process
HERE=os.path.dirname(os.path.abspath(__file__))
def pip(p):
    print('처음 한 번만 설치합니다:',p,flush=True);c=[sys.executable,'-m','pip','install','-q',p]
    if subprocess.run(c,stderr=subprocess.DEVNULL).returncode:subprocess.run(c+['--break-system-packages'],check=True)
def ffmpeg():
    f=shutil.which('ffmpeg')
    if f:return f
    try:import imageio_ffmpeg
    except ImportError:pip('imageio-ffmpeg');import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()
def need():
    for m,p in(('playwright','playwright'),('numpy','numpy'),('scipy','scipy'),('PIL','pillow')):
        try:__import__(m)
        except ImportError:pip(p)
    ffmpeg()
def page(pw,cfg):
    exe=next((p for p in[*[x for x in sorted(glob.glob('/opt/pw-browsers/chromium_headless_shell-*/*/*')) if os.path.basename(x) in('headless_shell','chrome-headless-shell')],*sorted(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')),'/usr/bin/google-chrome','/usr/bin/chromium'] if os.path.isfile(p) and os.access(p,os.X_OK)),None)
    kw=dict(args=['--allow-file-access-from-files','--force-color-profile=srgb'])
    try:b=pw.chromium.launch(executable_path=exe,**kw)
    except Exception:
        try:b=pw.chromium.launch(channel='chrome',**kw)
        except Exception:
            print('처음 한 번만 설치합니다: 화면을 그릴 브라우저(Chromium)',flush=True);subprocess.run([sys.executable,'-m','playwright','install','chromium'])
            try:b=pw.chromium.launch(**kw)
            except Exception as e:sys.exit('브라우저를 열지 못했습니다. 리눅스라면 실행하세요: sudo '+sys.executable+' -m playwright install-deps chromium\n'+str(e)[:400])
    p=b.new_page();p.goto((Path(HERE)/'engine'/'index.html').as_uri());return p,p.evaluate('c=>load(c)',cfg)
def part(cfg,a,b,fn,fps):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        p,_=page(pw,cfg);ff=subprocess.Popen([ffmpeg(),'-v','error','-y','-f','image2pipe','-c:v','mjpeg','-framerate',str(fps),'-i','-','-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-profile:v','high','-preset','medium','-crf','17','-r',str(fps),'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-video_track_timescale','60000',fn],stdin=subprocess.PIPE);last=b''
        for i in range(a,b,12):
            for s in p.evaluate('([a,b])=>shot(a,b)',[i,min(b,i+12)]):
                if s:last=base64.b64decode(s)
                ff.stdin.write(last)
        ff.stdin.close();sys.exit(ff.wait())
def main():
    need();from playwright.sync_api import sync_playwright
    a=sys.argv[1:];cfg=json.load(open(a[0],encoding='utf-8'))
    if '--fps' in a:cfg['fps']=int(a[a.index('--fps')+1])
    with sync_playwright() as pw:
        p,I=page(pw,cfg);stem=os.path.splitext(os.path.abspath(a[0]))[0]
        p.evaluate('T=>{for(let t=0;t<T;t+=.1)draw(t)}',I['total'])
        for s in I['scenes']:p.evaluate('t=>draw(t)',s['settle'])
        if '--check' in a:
            from PIL import Image;import io
            wide=I['W']>I['H'];tw=640 if wide else 360;th=round(tw*I['H']/I['W']);cols=3 if wide else 4;n=len(I['scenes'])*2;im=Image.new('RGB',(cols*(tw+8),-(-n//cols)*(th+8)),'#888');k=0
            for s in I['scenes']:
                for t in(s['t']+(s['settle']-s['t'])*.55,s['settle']):
                    d=p.evaluate("t=>{draw(t);return c.toDataURL('image/jpeg',.92).slice(23)}",t);im.paste(Image.open(io.BytesIO(base64.b64decode(d))).resize((tw,th)),(k%cols*(tw+8),k//cols*(th+8)));k+=1
            im.save(stem+'_check.jpg',quality=92);print('미리보기:',stem+'_check.jpg','(장면마다 움직이는 중 / 다 멈춘 뒤)')
        for i,s in enumerate(I['scenes']):print(f"  {i+1}. {s['type']:9}{s['t']:6.1f}초부터 {s['d']:.1f}초")
        print(f"길이 {I['total']:.1f}초, {I['W']}x{I['H']}, {I['fps']}fps");w=p.evaluate('warns()');print('\n'.join('경고 '+x for x in w) if w else '경고 없음')
    if '--check' in a:return
    out=a[1];t0=time.time();os.makedirs(os.path.dirname(os.path.abspath(out)),exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        sys.path.insert(0,HERE);import sound;sound.make(I,d+'/a.wav','--no-music' not in a)
        k=max(1,min(4,os.cpu_count() or 1));N=I['frames'];cut=[N*i//k for i in range(k+1)];P=[Process(target=part,args=(cfg,cut[i],cut[i+1],f'{d}/{i}.mp4',I['fps'])) for i in range(k)];[x.start() for x in P];[x.join() for x in P]
        if any(x.exitcode for x in P):sys.exit('렌더 실패')
        open(d+'/l.txt','w',encoding='utf-8').write(''.join(f"file '{i}.mp4'\n" for i in range(k)))
        subprocess.run([ffmpeg(),'-v','error','-y','-f','concat','-safe','0','-i',d+'/l.txt','-i',d+'/a.wav','-map','0:v','-map','1:a','-c:v','copy','-af','loudnorm=I=-15:TP=-1.5:LRA=11','-ar','44100','-c:a','aac','-b:a','192k','-t',f"{I['total']:.4f}",'-movflags','+faststart',out],check=True)
    print(f'완성: {out} ({os.path.getsize(out)/1e6:.1f}MB, 렌더 {time.time()-t0:.0f}초)')
if __name__=='__main__':main()
