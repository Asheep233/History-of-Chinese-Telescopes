"""Foreground bounded supervisor. No system service or autostart."""
import argparse
import json
import shutil
import sqlite3
import subprocess
import sys
import time
from datetime import datetime,timezone
from pathlib import Path


def emit(root,action,**data):
    with (root/'run.jsonl').open('a',encoding='utf8') as f:
        print(json.dumps(dict(utc=datetime.now(timezone.utc).isoformat(),action=action,**data)),file=f)


def supervise(root,duration,interval,cycles,requests,live,free_mb,timeout):
    start=time.monotonic()
    deadline=start+duration
    reserved=failures=completed=0
    guard=sqlite3.connect(root/'supervisor.sqlite',timeout=0)
    try:
        guard.execute('BEGIN EXCLUSIVE')
        emit(root,'start',duration=duration,interval=interval,cycles=cycles,live=live,requests=requests)
        reason='duration'
        while time.monotonic()<deadline:
            if (root/'STOP').exists():
                reason='stop'
                break
            if (root/'PAUSE').exists():
                time.sleep(min(1,max(0,deadline-time.monotonic())))
                continue
            if completed>=cycles or failures>=3:
                reason='cycles' if completed>=cycles else 'failures'
                break
            if shutil.disk_usage(root).free<free_mb*1024**2:
                reason='disk'
                break
            cmd=[sys.executable,'-X','utf8','-B','-m','hre.flow',str(root),'--limit','1']
            if live and reserved+2<=requests:
                cmd.append('--live')
                reserved+=2
            completed+=1
            try:
                r=subprocess.run(cmd,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,
                                 timeout=min(timeout,max(.1,deadline-time.monotonic())))
                code=r.returncode
            except subprocess.TimeoutExpired:
                code='timeout'
            failures=failures+1 if code else 0
            emit(root,'cycle',number=completed,result=code,reserved=reserved)
            until=min(deadline,time.monotonic()+interval)
            while completed<cycles and time.monotonic()<until and not (root/'STOP').exists():
                time.sleep(min(1,max(0,until-time.monotonic())))
        emit(root,'end',reason=reason,elapsed=round(time.monotonic()-start,2),cycles=completed,
             reserved=reserved,failures=failures)
        return int(failures>0 or reason=='disk')
    finally:
        guard.close()


def main():
    p=argparse.ArgumentParser()
    p.add_argument('root',type=Path)
    p.add_argument('mode',choices=['run','pause','resume','stop'])
    for name,default in [('duration',300),('interval',60),('cycles',5),('requests',0),
                         ('free-mb',512),('timeout',90)]:
        p.add_argument('--'+name,type=int,default=default)
    p.add_argument('--live',action='store_true')
    a=p.parse_args()
    if not (a.root/'audit.sqlite').is_file():
        p.error('initialize flow first')
    if a.mode=='run':
        if not (1<=a.duration<=28800 and 1<=a.interval<=3600 and 1<=a.cycles<=480 and
                0<=a.requests<=20 and 128<=a.free_mb<=100000 and 1<=a.timeout<=300):
            p.error('invalid resource bounds')
        if a.live and (a.interval<30 or a.requests<2):
            p.error('live needs interval >=30 and request budget >=2')
        return supervise(a.root,a.duration,a.interval,a.cycles,a.requests,a.live,a.free_mb,a.timeout)
    if a.mode=='resume':
        for name in ('PAUSE','STOP'):
            (a.root/name).unlink(missing_ok=True)
    else:
        (a.root/a.mode.upper()).touch(exist_ok=True)
    emit(a.root,a.mode)


if __name__=='__main__':
    raise SystemExit(main())

