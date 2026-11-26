#!/usr/bin/env python3
"""Check local Markdown/HTML file links; external URLs are not fetched.

Skips fenced/inline code and hidden implementation directories. Absolute NAS
paths are checked separately as external evidence, never treated as repo links.
"""
import argparse
import json
import os
import re
import html
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]

def documents(root):
    for base, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if not d.startswith('.') and d not in {'__pycache__', 'node_modules'})
        for name in sorted(files):
            if name.endswith(('.md', '.html')) and (Path(base) / name).is_file():
                yield Path(base) / name

def links(text):
    # Preserve offsets for actionable line numbers and safe repairs.
    text = re.sub(r'(?ms)^\s*(`{3,}|~{3,}).*?^\s*\1\s*$', lambda m: ' ' * len(m[0]), text)
    text = re.sub(r'(`+)[^`\n]*?\1', lambda m: ' ' * len(m[0]), text)
    pattern = r'!?\[[^\]\n]*\]\(\s*(<[^>\n]+>|[^\s()]+(?:\([^()]*\)[^\s()]*)*)[^\n)]*\)|^\s*\[[^]\n]+\]:\s*(<[^>\n]+>|\S+)|(?:href|src)=["\']([^"\']+)["\']'
    for m in re.finditer(pattern, text, re.M | re.I):
        group = next(i for i in (1,2,3) if m[i] is not None)
        raw = m[group]
        start,end = m.span(group)
        if raw.startswith('<') and raw.endswith('>'):
            raw=raw[1:-1]; start+=1; end-=1
        yield start,end,raw

def anchors(path):
    text=path.read_text(errors='replace')
    text=re.sub(r'(?ms)^ {0,3}(`{3,}|~{3,}).*?^ {0,3}\1[ \t]*$', '', text)
    found=set(re.findall(r'(?:id|name)=["\']([^"\']+)["\']',text))
    seen={}
    for line in text.splitlines():
        m=re.match(r"^ {0,3}#{1,6}\s+(.+?)\s*#*\s*$",line)
        if not m: continue
        heading=re.sub(r"<[^>]*>","",m[1])
        heading=re.sub(r"\[([^]]+)\]\([^)]*\)",r"\1",heading)
        slug=re.sub(r"[^\w\- ]", "", html.unescape(heading).lower()).replace(" ","-")
        n=seen.get(slug,0); seen[slug]=n+1
        found.add(slug+("-"+str(n) if n else ""))
    return found

def check(root):
    missing=[]; external=[]; fragments=[]; routes=[]; count=0; pages=0; cache={}
    for path in documents(root):
        pages+=1
        text=path.read_text(errors='replace')
        for start,end,raw in links(text):
            parsed=urlsplit(raw)
            if parsed.scheme or raw.startswith('//'):
                continue
            count+=1
            target=Path(unquote(parsed.path)) if parsed.path else path
            if parsed.path in {'/', '/docs/', '/admin/docs/'}:
                routes.append(raw); continue
            if parsed.path.startswith('/') and re.search(r'\.[a-zA-Z]+:\d+$',str(target)):
                target=Path(str(target).rsplit(':',1)[0])
            absolute=target.is_absolute()
            if not absolute: target=path.parent/target
            try: present=target.exists()
            except PermissionError: present=False  # another user's path: unverifiable, listed as missing evidence
            if not present:
                row={'file':str(path.relative_to(root)), 'line':text.count('\n',0,start)+1,'target':raw}
                (external if absolute and not str(target).startswith(str(root)+'/') else missing).append(row)
            elif parsed.fragment and target.is_file() and target.suffix in {'.md','.html'}:
                key=str(target.resolve())
                if key not in cache: cache[key]=anchors(target)
                if unquote(parsed.fragment) not in cache[key]:
                    fragments.append({'file':str(path.relative_to(root)), 'line':text.count('\n',0,start)+1,'target':raw})
    return {'pages':pages,'local_links':count,'missing':missing,'external_missing':external,'missing_fragments':fragments,'web_routes':sorted(set(routes)),'scope':'Visible Markdown/HTML file and heading/HTML-id targets; hidden implementation dirs excluded; external URL availability not fetched'}

# Pages that every agent loads; growth here is paid in every session's context.
LINE_LIMITS={'development/agents/project-team.md':80}

def oversized(root):
    return [f'{name}: {n} lines > {limit}' for name,limit in LINE_LIMITS.items()
            if (root/name).is_file() and (n:=len((root/name).read_text().splitlines()))>limit]

def self_test():
    assert [x[2] for x in links('[a](a.md) ![x](x.svg) [b](a(b).md)')]==['a.md','x.svg','a(b).md']
    assert list(links('```md\n[a](bad.md)\n```\n`[b](bad.md)`'))==[]
    assert [x[2] for x in links('[x]: <a b.md>\n<a href="a.md#x">')]==['a b.md','a.md#x']

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--json',type=Path)
    p.add_argument('--root',type=Path,default=ROOT)
    args=p.parse_args(); self_test(); result=check(args.root.resolve())
    if args.json: args.json.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(f"{result['pages']} pages; {result['local_links']} local links; {len(result['missing'])} missing local targets; {len(result['external_missing'])} missing external evidence paths; {len(result['missing_fragments'])} missing fragments")
    for row in result['missing'] + result['missing_fragments']: print(f"{row['file']}:{row['line']}: {row['target']}")
    over=oversized(args.root.resolve())
    for row in over: print(row)
    raise SystemExit(bool(result['missing'] or result['missing_fragments'] or over))
