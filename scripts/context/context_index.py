#!/usr/bin/env python3
"""Local, read-only source index for Claude Code. Uses only Python stdlib."""
import argparse, hashlib, json, os, re, subprocess, sys
from pathlib import Path
from datetime import datetime, timezone
VERSION=2
EXCLUDED_DIRS={'.git','.hg','.svn','node_modules','vendor','dist','build','coverage','.next','.nuxt','.svelte-kit','.venv','venv','__pycache__','.pytest_cache','.mypy_cache','.turbo','target','bin','obj','Pods'}
EXCLUDED_NAMES={'.env','.npmrc','.pypirc','.netrc','credentials','credentials.json','secrets.json','id_rsa','id_ed25519'}
EXCLUDED_SUFFIXES={'.pem','.key','.p12','.pfx','.jks','.keystore','.sqlite','.db','.png','.jpg','.jpeg','.gif','.webp','.ico','.pdf','.zip','.gz','.7z','.mp4','.mov','.mp3','.wav','.woff','.woff2','.ttf','.otf','.exe','.dll','.so','.dylib','.class','.jar'}
MAX_BYTES=2_000_000
GENERATED=re.compile(r'(\.min\.(js|css)|^package-lock\.json|^pnpm-lock\.yaml)$')
SECRET_DATA=re.compile(r'(secret|credential|service[-_]?account).*\.(json|ya?ml|toml|ini|cfg|properties|xml)$')
TEXT_EXT={'.py','.js','.jsx','.ts','.tsx','.mjs','.cjs','.java','.kt','.kts','.go','.rs','.cs','.cpp','.cc','.c','.h','.hpp','.php','.rb','.swift','.scala','.vue','.svelte','.html','.css','.scss','.less','.json','.jsonc','.yaml','.yml','.toml','.ini','.cfg','.md','.mdx','.sh','.bash','.ps1','.sql','.graphql','.gql','.xml','.gradle','.properties','.tf','.dockerfile'}
STOP={'the','and','for','with','from','that','this','into','where','when','what','does','how','are','can','should','please','file','files','code','project','function','class','method','using','use','find','show','explain','update','change','add','make','fix','implement','create','test','tests'}
def get_root(v):
 p=Path(v or '.').expanduser().resolve()
 if not p.exists() or not p.is_dir(): raise SystemExit('Project root is not a directory: '+str(p))
 return p
def cache_file(root):
 key=hashlib.sha256(str(root).encode()).hexdigest()[:24]; d=Path(os.environ.get('CLAUDE_CONFIG_DIR') or Path.home()/'.claude')/'context-index'; d.mkdir(parents=True,exist_ok=True); return d/(key+'.json')
def git_files(root):
 try:
  cp=subprocess.run(['git','-C',str(root),'ls-files','--cached','--others','--exclude-standard','-z'],capture_output=True,check=True)
  return [root/s for s in cp.stdout.decode('utf-8','replace').split('\0') if s]
 except Exception: return None
def files_for(root):
 candidates=git_files(root)
 if candidates is None:
  candidates=[]
  for base,dirs,names in os.walk(root):
   dirs[:]=[d for d in dirs if d not in EXCLUDED_DIRS]
   candidates.extend(Path(base)/n for n in names)
 out=[]
 for p in candidates:
  try:
   rel=p.relative_to(root); name=p.name.lower()
   if any(x in EXCLUDED_DIRS for x in rel.parts) or name in EXCLUDED_NAMES or name.startswith('.env.') or SECRET_DATA.search(name) or GENERATED.search(name): continue
   if p.suffix.lower() in EXCLUDED_SUFFIXES or p.is_symlink() or not p.is_file() or p.stat().st_size>MAX_BYTES: continue
   if p.suffix.lower() not in TEXT_EXT and name not in {'dockerfile','makefile','gemfile','procfile','justfile'}: continue
   out.append(p)
  except OSError: pass
 return sorted(set(out),key=lambda x:str(x).lower())
def parse_file(text, ext):
 syms=[]; imports=[]
 pats={
  'py':r'^\s*(?:async\s+)?(?:def|class)\s+([A-Za-z_]\w*)',
  'js':r'^\s*(?:export\s+)?(?:default\s+)?(?:async\s+)?(?:function|class)\s+([\w$]+)|^\s*(?:export\s+)?(?:const|let|var)\s+([\w$]+)\s*=\s*(?:async\s*)?(?:\([^\n]*\)|[\w$]+)\s*=>',
  'jsx':r'^\s*(?:export\s+)?(?:default\s+)?(?:async\s+)?(?:function|class)\s+([\w$]+)|^\s*(?:export\s+)?(?:const|let|var)\s+([\w$]+)\s*=\s*(?:async\s*)?(?:\([^\n]*\)|[\w$]+)\s*=>',
  'ts':r'^\s*(?:export\s+)?(?:default\s+)?(?:abstract\s+)?(?:async\s+)?(?:function|class|interface|type|enum)\s+([\w$]+)|^\s*(?:export\s+)?(?:const|let|var)\s+([\w$]+)\s*=\s*(?:async\s*)?(?:\([^\n]*\)|[\w$]+)\s*=>',
  'tsx':r'^\s*(?:export\s+)?(?:default\s+)?(?:abstract\s+)?(?:async\s+)?(?:function|class|interface|type|enum)\s+([\w$]+)|^\s*(?:export\s+)?(?:const|let|var)\s+([\w$]+)\s*=\s*(?:async\s*)?(?:\([^\n]*\)|[\w$]+)\s*=>',
  'go':r'^\s*(?:func\s+(?:\([^)]*\)\s*)?|type\s+)([A-Za-z_]\w*)',
  'rs':r'^\s*(?:pub\s+)?(?:async\s+)?(?:fn|struct|enum|trait|type|mod)\s+([A-Za-z_]\w*)'
 }
 pat=pats.get(ext)
 for no,line in enumerate(text.splitlines(),1):
  if pat:
   m=re.search(pat,line)
   if m:
    vals=[x for x in m.groups() if x]
    if vals: syms.append({'name':vals[-1],'line':no})
  for m in re.finditer(r'(?:from\s+|import\s+|require\(|use\s+)["\']([^"\']+)["\']',line):
   if m.group(1) not in imports: imports.append(m.group(1))
  if ext=='py':
   m=re.match(r'\s*from\s+(\.*[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*|\.+)\s+import|\s*import\s+([A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*)',line)
   if m:
    val=m.group(1) or m.group(2)
    if val not in imports: imports.append(val)
  elif ext=='go':
   m=re.match(r'\s*import\s+"([^"]+)"',line)
   if m and m.group(1) not in imports: imports.append(m.group(1))
  elif ext=='rs':
   m=re.match(r'\s*use\s+([A-Za-z_]\w*(?:::[A-Za-z_]\w*)*)',line)
   if m and m.group(1) not in imports: imports.append(m.group(1))
 return syms[:300],imports[:100]
def load_index(root,force=False):
 cf=cache_file(root)
 try: olddata=json.loads(cf.read_text(encoding='utf-8'))
 except Exception: olddata={}
 old=olddata.get('files',{}) if olddata.get('version')==VERSION and olddata.get('root')==str(root) else {}
 now={}; changed=[]
 for p in files_for(root):
  rel=p.relative_to(root).as_posix()
  try:
   st=p.stat(); prev=old.get(rel)
   if not force and prev and prev.get('size')==st.st_size and prev.get('mtime_ns')==st.st_mtime_ns: now[rel]=prev; continue
   body=p.read_text(encoding='utf-8',errors='replace'); syms,imps=parse_file(body,p.suffix.lower().lstrip('.'))
   now[rel]={'size':st.st_size,'mtime_ns':st.st_mtime_ns,'lang':p.suffix.lower().lstrip('.') or p.name,'symbols':syms,'imports':imps}; changed.append(rel)
  except OSError: pass
 removed=sorted(set(old)-set(now)); data={'version':VERSION,'root':str(root),'updated_at':datetime.now(timezone.utc).isoformat(),'files':now}
 tmp=cf.with_suffix(f'.{os.getpid()}.tmp'); tmp.write_text(json.dumps(data,separators=(',',':')),encoding='utf-8'); tmp.replace(cf)
 return data,changed,removed
def words(s): return {x.lower() for x in re.findall(r'[A-Za-z0-9_./-]{2,}',s) if x.lower() not in STOP}
def build(a):
 r=get_root(a.root); d,ch,rm=load_index(r,a.full); print(f"Indexed {len(d['files'])} eligible text files locally. Updated: {len(ch)}; removed: {len(rm)}."); print('Cache stored outside project. No project source files were modified.')
def query(a):
 r=get_root(a.root); d,ch,rm=load_index(r); q=words(a.query)
 if not q: print('Use a more specific query.'); return
 hits=[]
 for path,rec in d['files'].items():
  names=[s['name'] for s in rec['symbols']]; hay=' '.join([path,*names,*rec['imports']]).lower(); n=sum(t in hay for t in q)
  if n: hits.append((n*4+sum(2 for t in q if t in path.lower())+sum(3 for s in names for t in q if t in s.lower()),path,rec))
 hits.sort(key=lambda x:(-x[0],x[1])); cap=max(1,min(a.limit,20)); print(f"Query: {a.query} | Showing {min(cap,len(hits))} of {len(hits)} candidate paths")
 if ch or rm: print(f"Local cache refreshed: {len(ch)} changed, {len(rm)} removed")
 for score,path,rec in hits[:cap]:
  syms=[f"{s['name']}:{s['line']}" for s in rec['symbols'] if any(t in s['name'].lower() for t in q)][:5]
  print(f"- {path} [{rec['lang']}] relevance={score}"+(f" | symbols: {', '.join(syms)}" if syms else ''))
 if not hits: print('No index match. Continue with normal targeted search; absence here does not prove the code is absent.')
def search(a):
 r=get_root(a.root); d,_,_=load_index(r); needle=a.text.lower(); found=[]
 if not needle: raise SystemExit('Search text cannot be empty.')
 for rel in d['files']:
  try:
   with (r/rel).open('r',encoding='utf-8',errors='replace') as f:
    for no,line in enumerate(f,1):
     if needle in line.lower():
      line=line.strip().replace('\t',' '); line=line[:217]+'...' if len(line)>220 else line; found.append((rel,no,line))
      if len(found)>=a.limit: break
  except OSError: pass
  if len(found)>=a.limit: break
 print(f'Literal matches (maximum {a.limit}): {len(found)}')
 for rel,no,line in found: print(f'{rel}:{no}: {line}')
 if not found: print('No literal match. Try another term or normal targeted search.')
def related(a):
 r=get_root(a.root); d,_,_=load_index(r); target=a.file.replace('\\','/')
 while target.startswith('./'): target=target[2:]
 if target not in d['files']:
  matches=[p for p in d['files'] if p.endswith(target)]
  if len(matches)!=1: print('File not found or ambiguous: '+', '.join(matches[:10])); return
  target=matches[0]
 rec=d['files'][target]; print('File: '+target); print('Symbols: '+(', '.join(f"{x['name']}:{x['line']}" for x in rec['symbols'][:25]) or '(none detected)')); print('Imports: '+(', '.join(rec['imports'][:25]) or '(none detected)'))
 base=Path(target).stem.lower(); reverse=[]
 for p,x in d['files'].items():
  if p!=target and any((Path(i).stem.lower()==base) or (i.split('.')[-1].split('::')[-1].lower()==base) for i in x['imports']): reverse.append(p)
 print('Possible importers: '+(', '.join(reverse[:20]) if reverse else '(not resolved by lightweight import matching; use symbol search if needed)'))
 tests=[p for p in d['files'] if p!=target and base in Path(p).stem.lower() and re.search(r'(^|[/_.-])(tests?|spec|__tests__)([/_.-]|$)',p.lower())]
 print('Possible tests: '+(', '.join(tests[:20]) if tests else '(none matched by name; search for usages if tests matter)'))
def status(a):
 r=get_root(a.root); cf=cache_file(r)
 try: d=json.loads(cf.read_text(encoding='utf-8')); print('Project: '+str(r)); print('Indexed files: '+str(len(d.get('files',{})))); print('Last refreshed: '+d.get('updated_at','unknown')); print('Cache: '+str(cf))
 except Exception: print('Index not built yet. Run the build command.')
def main():
 p=argparse.ArgumentParser(description='Read-only local project context index'); sub=p.add_subparsers(dest='cmd',required=True)
 b=sub.add_parser('build'); b.add_argument('--root',default='.'); b.add_argument('--full',action='store_true'); b.set_defaults(fn=build)
 q=sub.add_parser('query'); q.add_argument('query'); q.add_argument('--limit',type=int,default=10); q.add_argument('--root',default='.'); q.set_defaults(fn=query)
 s=sub.add_parser('search'); s.add_argument('text'); s.add_argument('--limit',type=int,default=25); s.add_argument('--root',default='.'); s.set_defaults(fn=search)
 x=sub.add_parser('related'); x.add_argument('file'); x.add_argument('--root',default='.'); x.set_defaults(fn=related)
 t=sub.add_parser('status'); t.add_argument('--root',default='.'); t.set_defaults(fn=status)
 try: sys.stdout.reconfigure(errors='replace')  # Windows consoles can't print every path/line
 except Exception: pass
 a=p.parse_args(); a.fn(a)
if __name__=='__main__': main()
