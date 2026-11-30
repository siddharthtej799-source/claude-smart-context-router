#!/usr/bin/env python3
"""End-to-end checks in throwaway folders; never touches your real ~/.claude. Run: python tests/test_package.py"""
import os, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INSTALLER = 'scripts/install/installer.py'
INDEX = 'scripts/context/context_index.py'
OLD = '<!-- BEGIN CLAUDE-SMART-ROUTER -->\nold router\n<!-- END CLAUDE-SMART-ROUTER -->'


def snapshot(d):
    return {p.relative_to(d).as_posix(): p.read_bytes() if p.is_file() else None
            for p in d.rglob('*') if p.relative_to(d).parts[0] != 'backups'}


class Package(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='scr test '))  # space in path on purpose
        self.c = self.tmp / '.claude'
        self.c.mkdir()
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def run_py(self, script, *args, ok=True):
        env = dict(os.environ, CLAUDE_CONFIG_DIR=str(self.c))
        r = subprocess.run([sys.executable, str(ROOT / script), *args], capture_output=True, text=True,
                           encoding='utf-8', errors='replace', env=env)
        if ok: self.assertEqual(r.returncode, 0, r.stderr)
        return r

    def test_fresh_install_then_uninstall_leaves_nothing(self):
        self.run_py(INSTALLER, 'install')
        self.assertTrue((self.c / 'skills/smart-work/SKILL.md').is_file())
        self.run_py(INSTALLER, 'uninstall')
        self.assertEqual(snapshot(self.c), {})

    def test_existing_setup_is_restored_byte_for_byte_after_reinstall(self):
        (self.c / 'agents').mkdir()
        (self.c / 'agents/quick-worker.md').write_bytes(b'mine\r\n')
        (self.c / 'agents/Explore.md').write_bytes(b'keep\n')
        md = ('﻿' + OLD + '\n\n## My rules — above block\nkeep me\n').replace('\n', '\r\n').encode('utf-8')
        (self.c / 'CLAUDE.md').write_bytes(md)
        before = snapshot(self.c)
        self.run_py(INSTALLER, 'install')
        self.run_py(INSTALLER, 'install')
        text = (self.c / 'CLAUDE.md').read_bytes().decode('utf-8-sig')
        self.assertEqual(text.count('BEGIN SMART-CONTEXT-ROUTER'), 1)
        self.assertNotIn('CLAUDE-SMART-ROUTER', text)
        self.assertLess(text.index('SMART-CONTEXT-ROUTER'), text.index('## My rules'))
        self.run_py(INSTALLER, 'uninstall')
        self.assertEqual(snapshot(self.c), before)

    def test_edits_made_after_install_survive_uninstall(self):
        self.run_py(INSTALLER, 'install')
        (self.c / 'agents/quick-worker.md').write_text('edited')
        with open(self.c / 'CLAUDE.md', 'a', encoding='utf-8') as f: f.write('\nlater note\n')
        self.run_py(INSTALLER, 'uninstall')
        self.assertEqual((self.c / 'agents/quick-worker.md').read_text(), 'edited')
        self.assertIn('later note', (self.c / 'CLAUDE.md').read_text(encoding='utf-8'))
        self.assertNotIn('SMART-CONTEXT', (self.c / 'CLAUDE.md').read_text(encoding='utf-8'))

    def test_non_utf8_claude_md_changes_nothing(self):
        (self.c / 'CLAUDE.md').write_bytes(b'\xff\xfebad')
        before = snapshot(self.c)
        self.assertNotEqual(self.run_py(INSTALLER, 'install', ok=False).returncode, 0)
        self.assertEqual(snapshot(self.c), before)

    def test_index(self):
        p = self.tmp / 'proj'
        (p / 'tests').mkdir(parents=True)
        (p / 'auth.py').write_text('def login_user():\n    return "Invalid credentials — త"\n', encoding='utf-8')
        (p / 'app.py').write_text('from .auth import login_user\n')
        (p / 'tests/test_auth.py').write_text('import auth\n')
        (p / 'secrets.yaml').write_text('token: hunter2\n')
        (p / '.env').write_text('TOKEN=hunter2\n')
        (p / 'app.min.js').write_text('var x=1')
        (p / 'logo.png').write_bytes(b'\x89PNG')
        (p / 'node_modules').mkdir()
        (p / 'node_modules/dep.js').write_text('var y=2')
        run = lambda *a: self.run_py(INDEX, *a, '--root', str(p)).stdout
        self.assertIn('Indexed 3 ', run('build'))
        self.assertIn('login_user', run('query', 'login'))
        self.assertIn('auth.py:2', run('search', 'invalid credentials'))
        rel = run('related', './auth.py')
        self.assertIn('app.py', rel)
        self.assertIn('Possible tests: tests/test_auth.py', rel)
        self.assertNotIn('hunter2', run('search', 'hunter2').split('\n', 1)[1])
        (p / 'auth.py').write_text('def logout_user():\n    pass\n')
        self.assertIn('logout_user', run('query', 'logout'))
        (p / 'app.py').unlink()
        self.assertIn('1 removed', run('query', 'logout'))

    def test_missing_backup_keeps_file(self):
        (self.c / 'agents').mkdir()
        (self.c / 'agents/quick-worker.md').write_text('mine')
        self.run_py(INSTALLER, 'install')
        shutil.rmtree(self.c / 'backups')
        self.assertIn('backup is missing', self.run_py(INSTALLER, 'uninstall').stdout)
        self.assertTrue((self.c / 'agents/quick-worker.md').is_file())

    def test_agent_and_skill_definitions(self):
        def front(path):
            head = path.read_text(encoding='utf-8').split('---')[1]
            return dict(line.split(': ', 1) for line in head.strip().splitlines())
        models = {'quick-worker': 'haiku', 'standard-worker': 'sonnet', 'deep-reasoner': 'opus'}
        for name, model in models.items():
            f = front(ROOT / '.claude/agents' / (name + '.md'))
            self.assertEqual((f['name'], f['model']), (name, model))
            self.assertTrue(f['description'])
        for name in ('smart-context', 'smart-router', 'smart-work'):
            f = front(ROOT / '.claude/skills' / name / 'SKILL.md')
            self.assertEqual(f['name'], name)
            self.assertTrue(f['description'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
