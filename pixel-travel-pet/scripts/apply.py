#!/usr/bin/env python3
"""Apply a batch of edits to one file, all or nothing.

usage: python3 apply.py <file> <edits.txt>

edits.txt holds any number of blocks, applied in order, each to the result of the one before:

    @@@ old                      exact text, must occur exactly once
    <text>
    @@@ new
    <replacement; may be empty>
    @@@ end

    @@@ all old                  every occurrence (for a planned rename); says how many.
                                 A single word only matches whole words: "Bobo" won't touch hdBobo
    <text>
    @@@ new
    <replacement>
    @@@ end

    @@@ function hdScene         replaces the whole `function hdScene(...){...}`
    <the complete new function>
    @@@ end

    @@@ const DAYS               replaces the whole `const DAYS=...;` statement, however long
    <the complete new statement>
    @@@ end

    @@@ scene Taipei             replaces the whole `if (name === "Taipei") {...}` block inside hdScene;
    <the complete new if-block>  a name hdScene doesn't have yet is added at its end
    @@@ end

    @@@ line const SIPS=         replaces the one line that starts with this text (leading spaces ignored)
    <the complete new line(s)>
    @@@ end

If any edit fails, nothing is written and every failure is listed.
For an .html file, the page's scripts are syntax-checked before saving (needs node; skipped without it).
"""
import sys, re, os, subprocess, tempfile

HEAD = re.compile(r'^@@@ (old|all old|function [A-Za-z_$][\w$]*|const [A-Za-z_$][\w$]*|scene \S.*?|line \S.*?)[ \t]*$')

def blocks(text):
    lines, out, i = text.split('\n'), [], 0
    def take(i, stops):
        buf = []
        while i < len(lines) and not any(lines[i].rstrip() == s for s in stops):
            buf.append(lines[i]); i += 1
        if i >= len(lines): sys.exit('FAIL edits file: a block is missing "%s"' % stops[0])
        return '\n'.join(buf), i
    while i < len(lines):
        l = lines[i]
        if not l.strip(): i += 1; continue
        m = HEAD.match(l)
        if not m: sys.exit('FAIL edits file, line %d: expected "@@@ old", "@@@ all old", "@@@ function <name>", "@@@ const <name>", "@@@ scene <Name>" or "@@@ line <start>", got: %s' % (i + 1, l[:60]))
        kind = m.group(1)
        if kind in ('old', 'all old'):
            old, i = take(i + 1, ['@@@ new']); new, i = take(i + 1, ['@@@ end'])
            out.append((kind, old, new))
        else:
            new, i = take(i + 1, ['@@@ end'])
            out.append((kind, None, new))
        i += 1
    return out

def skip_literal(s, i):
    """i at a quote, template or comment start: return the index just after it (None if not one)."""
    c = s[i]
    if s.startswith('//', i): k = s.find('\n', i); return k if k > 0 else len(s)
    if s.startswith('/*', i): k = s.find('*/', i + 2); return k + 2 if k > 0 else len(s)
    if c in '\'"':
        k = i + 1
        while k < len(s) and s[k] != c: k += 2 if s[k] == '\\' else 1
        return k + 1
    if c == '`':
        k = i + 1
        while k < len(s) and s[k] != '`':
            if s[k] == '\\': k += 2
            elif s.startswith('${', k): k = match(s, k + 1)
            else: k += 1
        return k + 1
    return None

def match(s, i):
    """i at an opening bracket: return the index just after its partner."""
    pairs, stack, k = {'(': ')', '[': ']', '{': '}'}, [], i
    while k < len(s):
        j = skip_literal(s, k)
        if j is not None: k = j; continue
        c = s[k]
        if c in pairs: stack.append(pairs[c])
        elif c in ')]}':
            if not stack or stack.pop() != c: return -1
            if not stack: return k + 1
        k += 1
    return -1

def find_unique(s, pat, what):
    hits = [m.start() for m in re.finditer(pat, s)]
    if len(hits) != 1: return None, '%s found %d times (needs exactly 1)' % (what, len(hits))
    return hits[0], None

def span_function(s, name):
    st, err = find_unique(s, r'(?<![\w$.])function\s+' + re.escape(name) + r'\s*\(', 'function ' + name)
    if err: return None, err
    p = match(s, s.index('(', st))
    b = s.index('{', p) if p > 0 else -1
    e = match(s, b) if b >= 0 else -1
    if e < 0: return None, 'could not find the end of function ' + name
    return (st, e), None

def span_const(s, name):
    st, err = find_unique(s, r'(?<![\w$.])(?:const|let|var)\s+' + re.escape(name) + r'\s*=', 'const ' + name)
    if err: return None, err
    k = s.index('=', st) + 1
    while k < len(s):
        j = skip_literal(s, k)
        if j is not None: k = j; continue
        c = s[k]
        if c in '([{':
            k = match(s, k)
            if k < 0: return None, 'could not find the end of const ' + name
            continue
        if c in ';\n': break
        k += 1
    if k < len(s) and s[k] == ';': k += 1
    return (st, k), None

def span_scene(s, name):
    """The `if (name === "X") {...}` block inside hdScene. Returns ((start, end), error, added)."""
    fs, err = span_function(s, 'hdScene')
    if err: return None, err, False
    body = s[fs[0]:fs[1]]
    pat = re.compile(r'if\s*\(\s*name\s*===\s*([\'"])' + re.escape(name) + r'\1\s*\)\s*\{')
    hits = list(pat.finditer(body))
    if len(hits) > 1: return None, 'scene "%s" found %d times in hdScene (needs 0 or 1)' % (name, len(hits)), False
    if not hits:
        end = fs[1] - 1  # just before hdScene's closing }
        return (end, end), None, True
    st = fs[0] + hits[0].start(); b = fs[0] + hits[0].end() - 1; e = match(s, b)
    if e < 0: return None, 'could not find the end of scene "%s"' % name, False
    return (st, e), None, False

def span_line(s, start):
    pos, hits = 0, []
    for l in s.split('\n'):
        if l.lstrip().startswith(start): hits.append((pos, pos + len(l)))
        pos += len(l) + 1
    if len(hits) != 1: return None, 'line starting "%s" found %d times (needs exactly 1)' % (start[:50], len(hits))
    return hits[0], None

def js_ok(html):
    node = subprocess.run(['which', 'node'], capture_output=True, text=True).stdout.strip()
    if not node:
        return True, 'node not found, syntax not checked'
    code = '\n'.join(re.findall(r'<script>([\s\S]*?)</script>', html))
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f:
        f.write('new Function(require("fs").readFileSync(%r,"utf8"))' % (f.name + '.src'))
    open(f.name + '.src', 'w', encoding='utf-8').write(code)
    r = subprocess.run([node, f.name], capture_output=True, text=True)
    os.unlink(f.name); os.unlink(f.name + '.src')
    err = [l for l in r.stderr.splitlines() if 'Error' in l]
    return r.returncode == 0, (err[0] if err else 'ok')

def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    path, edits_path = sys.argv[1], sys.argv[2]
    s = open(path, encoding='utf-8').read()
    eds = blocks(open(edits_path, encoding='utf-8').read())
    if not eds:
        sys.exit('FAIL no edit blocks found')
    fails, notes = [], []
    for i, (kind, old, new) in enumerate(eds, 1):
        if kind == 'old':
            n = s.count(old) if old else 0
            if n != 1: fails.append('FAIL edit %d: old text found %d times (needs exactly 1): %r' % (i, n, old[:70])); continue
            s = s.replace(old, new)
        elif kind == 'all old':
            pat = re.compile(r'\b' + re.escape(old) + r'\b') if re.fullmatch(r'\w+', old or '') else re.compile(re.escape(old or '\0'))
            n = len(pat.findall(s)) if old else 0
            if n == 0: fails.append('FAIL edit %d: "all old" text not found: %r' % (i, old[:70])); continue
            s = pat.sub(lambda m: new, s); notes.append('edit %d replaced %d occurrences' % (i, n))
        else:
            what, name = kind.split(' ', 1)
            if what == 'scene':
                sp, err, added = span_scene(s, name)
                if err: fails.append('FAIL edit %d: %s' % (i, err)); continue
                if added: new = '\n  ' + new.strip() + '\n'; notes.append('edit %d added the new scene "%s" to hdScene' % (i, name))
            elif what == 'line':
                sp, err = span_line(s, name)
            else:
                sp, err = (span_function if what == 'function' else span_const)(s, name)
            if err: fails.append('FAIL edit %d: %s' % (i, err)); continue
            s = s[:sp[0]] + new + s[sp[1]:]
    if fails:
        print('\n'.join(fails)); print('NOTHING WRITTEN: fix the failing edits and run again'); sys.exit(1)
    if path.endswith('.html'):
        ok, msg = js_ok(s)
        if not ok:
            print('FAIL script syntax after the edits: ' + msg); print('NOTHING WRITTEN'); sys.exit(1)
    open(path, 'w', encoding='utf-8').write(s)
    for n in notes: print('NOTE ' + n)
    print('OK %d edits applied to %s' % (len(eds), path))

if __name__ == '__main__':
    main()
