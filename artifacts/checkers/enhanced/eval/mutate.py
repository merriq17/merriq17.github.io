import shutil, subprocess, os, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
SRC = open('enhanced_search.py').read()
M = {
 'M1 bound flag always EXACT':   ("flag = UPPER if best <= alpha0 else (LOWER if best >= beta else EXACT)", "flag = EXACT"),
 'M2 table ignores stored depth':("if d >= depth:\n                    self.tt_hits += 1", "if True:\n                    self.tt_hits += 1"),
 'M3 alpha never raised':        ("            if best > alpha:\n                alpha = best\n            if alpha >= beta:\n                self.cutoffs += 1", "            if alpha >= beta:\n                self.cutoffs += 1"),
 'M4 table key drops side':      ("self.tt.get((key, colour))\n            if e is not None", "self.tt.get((key, 0))\n            if e is not None"),
 'M5 ordering switched off':     ("        if self.use_order:\n            seqs = sorted(", "        if False:\n            seqs = sorted("),
 'M6 move cache ignores side':   ("ck = (key, colour)", "ck = key"),
 'M7 LOWER/UPPER bounds swapped':("if flag == LOWER:\n                        alpha = max(alpha, v)", "if flag == UPPER:\n                        alpha = max(alpha, v)"),
 'M8 time limit never fires':    ("time.perf_counter() >= self.deadline", "False"),
 'M9 no-move score is 0 not loss':("if not seqs:\n            return -WIN", "if not seqs:\n            return 0"),
 'M10 table never stores':       ("if old is None or old[1] <= depth:", "if False:"),
}
def run(item):
    name, (a, b) = item
    assert SRC.count(a) == 1, name
    d = tempfile.mkdtemp(dir='/tmp')
    for f in os.listdir('.'):
        if f.endswith('.py') or f.endswith('.pkl'): shutil.copy(f, d)
    shutil.copytree('../CheckersFinal-master', os.path.join(d, '..', os.path.basename(d) + '_g'), dirs_exist_ok=True) if False else None
    open(os.path.join(d, 'enhanced_search.py'), 'w').write(SRC.replace(a, b))
    return name, subprocess.run([sys.executable, '-m', 'unittest', 'test_enhanced'], cwd=d, capture_output=True, text=True)
if __name__ == '__main__':
    # harness.py locates the game relative to its own folder, so stage inside a sibling tree
    base = os.path.abspath('..')
    stage = tempfile.mkdtemp(dir='/tmp'); shutil.copytree(os.path.join(base, 'CheckersFinal-master'), os.path.join(stage, 'CheckersFinal-master'))
    def run2(item):
        name, (a, b) = item
        assert SRC.count(a) == 1, name
        d = os.path.join(stage, 'eval_' + name.split()[0]); os.makedirs(d)
        for f in os.listdir('.'):
            if f.endswith('.py'): shutil.copy(f, d)
        open(os.path.join(d, 'enhanced_search.py'), 'w').write(SRC.replace(a, b))
        p = subprocess.run([sys.executable, '-m', 'unittest', 'test_enhanced'], cwd=d, capture_output=True, text=True, timeout=900)
        return name, p
    with ThreadPoolExecutor(5) as ex:
        for name, p in ex.map(run2, M.items()):
            tail = p.stderr.strip().splitlines()
            failed = [l for l in tail if l.startswith(('FAIL:', 'ERROR:'))]
            print(('KILLED  ' if p.returncode else 'SURVIVED'), name, '|', ', '.join(f.split()[1] for f in failed)[:110])
