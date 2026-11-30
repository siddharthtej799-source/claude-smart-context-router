#!/usr/bin/env python3
"""Install/uninstall core shared by install.ps1, install.sh, uninstall.ps1 and uninstall.sh.

Safety rules:
- Every file it replaces is backed up first (~/.claude/backups/smart-context-router-<stamp>/).
- Only this package's marked block in CLAUDE.md is touched; the rest of the file is kept byte-for-byte
  (UTF-8, BOM and line endings preserved).
- Uninstall only removes or restores a file if it still matches what was installed. Files you edited
  after install are left in place and reported.
- Reinstalling keeps the original pre-install backups, so uninstall always returns to the state before
  the first install.
"""
import argparse, hashlib, json, os, shutil, sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ITEMS = [
    ('.claude/agents/quick-worker.md', 'agents/quick-worker.md'),
    ('.claude/agents/standard-worker.md', 'agents/standard-worker.md'),
    ('.claude/agents/deep-reasoner.md', 'agents/deep-reasoner.md'),
    ('.claude/skills/smart-context/SKILL.md', 'skills/smart-context/SKILL.md'),
    ('.claude/skills/smart-router/SKILL.md', 'skills/smart-router/SKILL.md'),
    ('.claude/skills/smart-work/SKILL.md', 'skills/smart-work/SKILL.md'),
    ('scripts/context/context_index.py', 'tools/context_index.py'),
]
BEGIN, END = '<!-- BEGIN SMART-CONTEXT-ROUTER -->', '<!-- END SMART-CONTEXT-ROUTER -->'
LEGACY = ('<!-- BEGIN CLAUDE-SMART-ROUTER -->', '<!-- END CLAUDE-SMART-ROUTER -->')  # earlier router-only release
MANIFEST = 'smart-context-router-manifest.json'
POLICY = (
    '## Smart Context + Quality-First Routing\n'
    'Find relevant files before reading them: use a known path directly, else targeted search, or the local index '
    '(`~/.claude/tools/context_index.py`) on larger projects. Do not re-read a file already read this session unless it '
    'changed. Still follow imports, callers, tests and config whenever correctness needs them; the index is a hint, never '
    'a reason to skip evidence. Delegate only substantial work, to one specialist: `quick-worker` (Haiku) for simple '
    'low-risk tasks, `standard-worker` (Sonnet) by default, `deep-reasoner` (Opus) for genuinely complex or high-risk '
    'tasks. Details: `/smart-context`, `/smart-router`, `/smart-work`.\n'
)


def sha(b): return hashlib.sha256(b).hexdigest()


def claude_dir(arg):
    return Path(arg or os.environ.get('CLAUDE_CONFIG_DIR') or Path.home() / '.claude').expanduser().resolve()


def read_text(p):
    """Return (text, bom, newline) so the file can be written back exactly as it was encoded."""
    raw = p.read_bytes()
    bom = raw.startswith(b'\xef\xbb\xbf')
    text = raw.decode('utf-8-sig')  # raises on non-UTF-8 instead of silently corrupting
    nl = '\r\n' if '\r\n' in text else '\n'
    return text.replace('\r\n', '\n'), bom, nl


def encode(text, bom, nl):
    return (b'\xef\xbb\xbf' if bom else b'') + text.replace('\n', nl).encode('utf-8')


def cut_block(text, begin, end):
    """Remove the first begin..end block. Returns (new_text, removed_block or None)."""
    a = text.find(begin)
    z = text.find(end, a) if a >= 0 else -1
    if a < 0 or z < 0: return text, None
    z += len(end)
    head, tail = text[:a].rstrip('\n'), text[z:].lstrip('\n')
    return (head + '\n\n' + tail if head and tail else head + tail), text[a:z]


def install(c):
    stamp = datetime.now().strftime('%Y%m%d-%H%M%S')
    bdir = c / 'backups' / ('smart-context-router-' + stamp)
    man_path = c / MANIFEST
    old = json.loads(man_path.read_text(encoding='utf-8-sig')) if man_path.exists() else {}
    old_files = {f['path']: f for f in old.get('files', [])}
    m = {'version': 2, 'claude_dir': str(c), 'backup_dirs': old.get('backup_dirs', []) + [str(bdir)], 'files': []}

    def backup(p):
        bdir.mkdir(parents=True, exist_ok=True)
        dst = bdir / p.relative_to(c).as_posix().replace('/', '__')
        shutil.copy2(p, dst)
        return str(dst)

    cm = c / 'CLAUDE.md'
    cm_existed = cm.exists()
    text, bom, nl = read_text(cm) if cm_existed else ('', False, '\n')  # read first: fail before any change

    for src, rel in ITEMS:
        d = c / rel
        prev = old_files.get(str(d))
        rec = {'path': str(d), 'existed': d.exists(), 'backup': None, 'created_dirs': []}
        if prev:  # reinstall: keep the record of the state before the FIRST install
            rec.update(existed=prev['existed'], backup=prev['backup'], created_dirs=prev.get('created_dirs', []))
            if d.exists() and sha(d.read_bytes()) != prev.get('sha256'): backup(d)  # user edits: keep a copy anyway
        elif d.exists():
            rec['backup'] = backup(d)
        missing = [p for p in [d.parent, *d.parent.parents] if not p.exists() and c in p.parents]
        rec['created_dirs'] = rec['created_dirs'] or [str(p) for p in missing]
        d.parent.mkdir(parents=True, exist_ok=True)
        data = (ROOT / src).read_bytes()
        d.write_bytes(data)
        rec['sha256'] = sha(data)
        m['files'].append(rec)

    prev_cm = old.get('claude_md') or {}
    if cm_existed and not prev_cm: backup(cm)
    # Put the block where an older one sat, so user text that refers to it ("the block above") stays true.
    block, mark, legacy = BEGIN + '\n' + POLICY + END, '\x00SCR\x00', None
    for b, e in ((BEGIN, END), LEGACY):
        i = text.find(b)
        j = text.find(e, i) if i >= 0 else -1
        if j < 0: continue
        if b == LEGACY[0]: legacy = text[i:j + len(e)]
        text = text[:i] + ('' if mark in text else mark) + text[j + len(e):]
    if mark in text: text = text.replace(mark, block)
    else: text = (text.rstrip('\n') + '\n\n' if text.strip() else '') + block + '\n'
    cm.write_bytes(encode(text, bom, nl))
    m['claude_md'] = {
        'path': str(cm),
        'existed': prev_cm.get('existed', cm_existed),
        'legacy_block': prev_cm.get('legacy_block') or legacy,
    }
    man_path.write_text(json.dumps(m, indent=2), encoding='utf-8')
    print('Installed Smart Context + Quality-First Router into ' + str(c))
    if bdir.exists(): print('Backups of replaced files: ' + str(bdir))
    if legacy: print('Replaced the older CLAUDE-SMART-ROUTER block in CLAUDE.md (uninstall puts it back).')
    print('Restart Claude Code / the Claude Desktop Code tab, then try /smart-work.')


def uninstall(c):
    man_path = c / MANIFEST
    if not man_path.exists():
        print('No install manifest found in ' + str(c) + '; nothing changed.')
        return 0
    m = json.loads(man_path.read_text(encoding='utf-8-sig'))
    kept = []
    for f in m.get('files', []):
        p = Path(f['path'])
        if not p.exists(): continue
        if sha(p.read_bytes()) != f.get('sha256'):
            kept.append(str(p)); continue
        b = Path(f['backup']) if f.get('backup') else None
        if not f.get('existed'): p.unlink()
        elif b and b.exists(): shutil.copy2(b, p)
        else: kept.append(str(p))

    # Folders this package created, deepest first; only empty ones go.
    for d in sorted({d for f in m.get('files', []) for d in f.get('created_dirs', [])}, key=len, reverse=True):
        try: Path(d).rmdir()
        except OSError: pass

    cmi = m.get('claude_md') or {}
    cm = Path(cmi['path']) if cmi.get('path') else None
    if cm and cm.exists():
        text, bom, nl = read_text(cm)
        old_block = cmi.get('legacy_block')
        if old_block and BEGIN in text and END in text and LEGACY[0] not in text:  # restore the old block in place
            i = text.find(BEGIN); j = text.find(END, i) + len(END)
            text = text[:i] + old_block + text[j:]
        else:
            text = cut_block(text, BEGIN, END)[0]
            if text and not text.endswith('\n'): text += '\n'
        if text.strip() or cmi.get('existed'): cm.write_bytes(encode(text, bom, nl))
        else: cm.unlink()

    man_path.unlink()
    print('Uninstalled Smart Context + Quality-First Router from ' + str(c))
    for k in kept: print('Kept (edited after install, or its backup is missing): ' + k)
    print('Backups were not deleted: ' + ', '.join(m.get('backup_dirs', [])))
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('action', choices=['install', 'uninstall'])
    ap.add_argument('--claude-dir', help='Claude config folder (default: $CLAUDE_CONFIG_DIR or ~/.claude)')
    a = ap.parse_args()
    if sys.version_info < (3, 8): sys.exit('Python 3.8 or newer is required.')
    c = claude_dir(a.claude_dir)
    try:
        return install(c) if a.action == 'install' else uninstall(c)
    except UnicodeDecodeError:
        sys.exit('CLAUDE.md is not UTF-8 text; nothing was changed to it. Re-save it as UTF-8 and run again.')


if __name__ == '__main__':
    sys.exit(main() or 0)
