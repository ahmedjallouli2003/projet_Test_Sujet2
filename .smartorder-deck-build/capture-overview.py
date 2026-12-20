from pathlib import Path
import os, subprocess, sys, time, urllib.request
root=Path.cwd()
build=root/'.smartorder-deck-build'
env={**os.environ,'STREAMLIT_BROWSER_GATHER_USAGE_STATS':'false'}
with (build/'capture-server.log').open('w',encoding='utf-8') as log:
    server=subprocess.Popen([str(root/'ai-engine/.venv/Scripts/python.exe'),'-m','streamlit','run','dashboard.py','--server.headless=true','--server.address=127.0.0.1','--server.port=18873','--server.fileWatcherType=none'],cwd=root/'ai-engine',stdout=log,stderr=log,env=env)
    try:
        for _ in range(65):
            if server.poll() is not None: raise RuntimeError('Le serveur local est indisponible.')
            try:
                if urllib.request.urlopen('http://127.0.0.1:18873/_stcore/health',timeout=.8).status==200: break
            except OSError: time.sleep(.25)
        node=Path(os.environ['USERPROFILE'])/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe'
        subprocess.run([str(node),str(build/'capture-overview.cjs')],cwd=root,check=True,timeout=50)
    finally:
        server.terminate()
        server.wait(timeout=5)

