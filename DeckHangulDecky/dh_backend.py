import asyncio, json, os, signal, shutil
from pathlib import Path
import decky

import dh_updates
ROOT=Path(__file__).resolve().parent
VERSION=(ROOT/"version.txt").read_text().strip()
DATA=Path(decky.DECKY_PLUGIN_RUNTIME_DIR)
READY=DATA/'ready-02'
PY=DATA/'.venv/bin/python'

def environment():
    env=os.environ.copy()
    for k in ['LD_LIBRARY_PATH','LD_PRELOAD','PYTHONPATH','PYTHONHOME']:
        env.pop(k,None)
    env['PATH']='/usr/local/bin:/usr/bin:/bin'
    env['XDG_RUNTIME_DIR']=f'/run/user/{os.getuid()}'
    env['PYTHONUTF8']='1'
    return env

class Plugin:
    update_message=""
    checking=False
    pending=None
    updated=False
    disabled=DATA/"disable-auto-update"

    async def set_auto(self, enabled):
        if enabled:
            self.disabled.unlink(missing_ok=True)
        else:
            self.disabled.touch()
            self.pending=None
        return await self.status()

    async def check_update(self, manual=False):
        if self.updated or self.checking or self.worker or self.setup or (not manual and self.disabled.exists()):
            return False
        self.checking=True
        self.update_message="새 버전 확인 중"
        try:
            self.pending=await asyncio.to_thread(dh_updates.check, ROOT.parent, VERSION, self.runtime_files)
            if self.disabled.exists() and not manual:
                self.pending=None
            self.update_message="업데이트 준비 완료" if self.pending else "최신 버전"
            return bool(self.pending)
        except Exception as e:
            self.update_message="확인 실패 · "+(str(e) or type(e).__name__)[:100]
            return False
        finally:
            self.checking=False

    async def apply_update(self):
        if self.checking or self.worker or self.setup or not self.pending or self.updated:
            return False
        version, files=self.pending
        self.pending=None
        try:
            self.apply_files(files)
            self.updated=True
            self.update_message=f"v{version} 설치 완료 · 게임이 종료되면 플러그인을 다시 로드합니다"
            return True
        except Exception as e:
            self.update_message="설치 실패 · "+str(e)[:90]
            return False

    worker=None
    setup=None
    progress=''
    async def _main(self):
        DATA.mkdir(exist_ok=True,parents=True)

    async def status(self):
        return dict(ja=(DATA/"model/japan_PP-OCRv4_rec_mobile.onnx").is_file(),version=VERSION,auto=not self.disabled.exists(),checking=self.checking,updated=self.updated,update=self.update_message,ready=READY.exists() and PY.exists(),busy=self.setup is not None,
                    message=self.progress, gst=bool(shutil.which('gst-launch-1.0',path=environment()['PATH']) or Path('/usr/bin/python3').exists()))

    async def install(self):
        if not self.setup and not self.worker:
            self.progress='설치 준비 중'
            self.setup=asyncio.create_task(self._install())
        return await self.status()

    async def prepare_japanese(self):
        if READY.exists() and PY.exists() and not self.setup and not self.worker:
            self.progress="일본어 인식 모델 받는 중 · 9.8 MB"
            self.setup=asyncio.create_task(self._install(japanese=True))
        return await self.status()

    async def _install(self, japanese=False):
        p=None
        try:
            if os.getuid()==0: raise RuntimeError('일반 사용자 권한으로 설치하세요')
            cmd=[str(PY),str(ROOT/"setup_model.py"),"--japanese"] if japanese else ["/bin/bash",str(ROOT/"install.sh")]
            p=await asyncio.create_subprocess_exec(*cmd,cwd=DATA,
                env=environment(),stdout=asyncio.subprocess.PIPE,stderr=asyncio.subprocess.STDOUT,start_new_session=True)
            async for line in p.stdout:
                if line.strip(): self.progress=line.decode(errors='replace').strip()[-190:]
            if await p.wait()==0:
                READY.touch()
                self.progress='설치 완료'
            else: self.progress='설치 실패 · '+self.progress
        except Exception as err: self.progress=str(err)
        finally:
            if p and p.returncode is None:
                try: os.killpg(p.pid,signal.SIGTERM)
                except ProcessLookupError: pass
                await p.wait()
            self.setup=None

    async def stop(self):
        p,self.worker=self.worker,None
        if p and p.returncode is None:
            try: os.killpg(p.pid,signal.SIGKILL)
            except ProcessLookupError: pass
            await p.wait()

    async def scan(self,lang,bottom):
        if lang not in ('eng_Latn','zho_Hans','jpn_Jpan') or not READY.exists() or self.setup:
            return {'error':'엔진 설치를 확인하세요'}
        try:
            if not self.worker or self.worker.returncode is not None:
                self.worker=await asyncio.create_subprocess_exec(str(PY),str(ROOT/'worker.py'),
                    cwd=DATA,env=environment(),stdin=asyncio.subprocess.PIPE,
                    stdout=asyncio.subprocess.PIPE,start_new_session=True)
            p=self.worker
            p.stdin.write((json.dumps([lang,bool(bottom)])+'\n').encode())
            await p.stdin.drain()
            while True:
                line=await asyncio.wait_for(p.stdout.readline(),45)
                if not line: raise RuntimeError('번역 프로세스 종료 · 메모리와 설치 상태를 확인하세요')
                if line.startswith(b'DH:captured'):
                    await decky.emit('dh_frame')
                elif line.startswith(b'DH:'): return json.loads(line[3:])
        except Exception as e:
            await self.stop()
            return {'error':str(e) or '번역 시간 초과'}

    async def _unload(self):
        if self.setup:
            task=self.setup
            task.cancel()
            await asyncio.gather(task,return_exceptions=True)
        await self.stop()
