"""Atualização local do HTML, com validação em pasta temporária."""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from extrair import ROOT, OUT, inventory

DIST = ROOT/'dist-html'
STATE = OUT/'manutencao.json'
HTML = 'Reiatsu Atelie.html'


def read(path):
    return json.loads(path.read_bytes())


def stamp():
    state = read(ROOT.parent/'game/.patch/state.json')
    return [state['version'], state['files']['ReiatsuOnline.pck']['sha256'],
            hashlib.sha256((ROOT.parent/'release.json').read_bytes()).hexdigest()]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--simular', action='store_true', help='Testa com os dados em cache sem publicar')
    cli.add_argument('--forcar', action='store_true', help='Atualiza mesmo sem mudança local')
    args = cli.parse_args()
    OUT.mkdir(exist_ok=True, parents=True)
    current = stamp()
    if not args.simular and not args.forcar and STATE.exists() and read(STATE)['jogo']==current and (DIST/HTML).exists():
        print('SEM_MUDANCA',current[0])
        return
    check = inventory(ROOT.parent)
    if not check['confere'] or not check['arquivos'] or current != stamp():
        raise RuntimeError('Instalação divergente ou atualização em andamento')
    with tempfile.TemporaryDirectory(dir=DIST) as tmp:
        work = Path(tmp)
        for name in ['app','scripts']:
            shutil.copytree(ROOT/name, work/name, ignore=shutil.ignore_patterns('index.html','__pycache__'))
        (work/'desktop').mkdir()
        shutil.copy2(ROOT/'desktop/package.json',work/'desktop/package.json')
        audit = work/'dist-html/auditoria'
        audit.mkdir(parents=True)
        if args.simular:
            for page in ['drops','recipes','relics','leveling']:
                shutil.copy2(OUT/(page+'.html'),audit)
        def run(script,*args):
            exe = ['node'] if script.endswith('.cjs') else [sys.executable,'-B','-X','utf8']
            subprocess.run([*exe,script,*args], cwd=work, check=True, timeout=240)
        run('scripts/oficial.py','--gerar',*(['--cache'] if args.simular else []))
        run('scripts/guias.py')
        db = read(audit/'oficial.json')
        previous = read(OUT/'oficial.json') if (OUT/'oficial.json').exists() else {}
        counts = {k:len(v) for k,v in db.items()}
        if any(not v or len(v)<len(previous.get(k,[])) for k,v in db.items()):
            raise ValueError('Redução de cobertura. Revisar tabelas antes de substituir o HTML.')
        diff = {}
        for k,v in db.items():
            old = previous.get(k,{} if isinstance(v,dict) else [])
            diff[k] = dict(novos=sorted(set(v)-set(old)), ausentes=sorted(set(old)-set(v)),
                           alterados=sorted(i for i in v if isinstance(v,dict) and i in old and v[i]!=old[i]))
        run('app/build.py')
        run('scripts/test_guias.cjs')
        run('scripts/test_progressao.cjs')
        if stamp()!=current:
            raise RuntimeError('O jogo mudou durante a atualização')
        report = dict(jogo=current, totais=counts, mudancas=diff,
                      revisao='Conferir habilidades e árvores nas notas oficiais. Fonte pública sem versão vinculada.')
        print('VALIDADO',current[0],counts)
        if args.simular:
            return
        if (DIST/HTML).exists():
            shutil.copy2(DIST/HTML,DIST/'Reiatsu Atelie.anterior.html')
        for name in ['guias.json','drops_oficiais.json']:
            (work/'app'/name).replace(ROOT/'app'/name)
        for p in audit.iterdir():
            if p.name not in ('test.html','tree.html'):
                p.replace(OUT/p.name)
        (work/'dist-html'/HTML).replace(DIST/HTML)
        state = work/'estado.json'
        state.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
        state.replace(STATE)
        print('ATUALIZADO', current[0])


if __name__=='__main__':
    main()
