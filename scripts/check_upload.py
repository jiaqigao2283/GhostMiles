"""Check the staged upload tree without printing credential values.

Only reads Git objects and filenames; does not delete or rewrite local files.
"""
import re
import subprocess
import sys
from pathlib import PurePosixPath

PATTERNS = {
    'private-key': rb'-----BEGIN (?:OPENSSH |RSA |EC |DSA |ENCRYPTED )?PRIVATE KEY-----',
    'github-token': rb'(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{50,})',
    'aws-access-key': rb'\b(?:AKIA|ASIA)[A-Z0-9]{16}\b',
    'api-token': rb'\bsk-(?:proj-|svcacct-)?[A-Za-z0-9_-]{35,}',
    'credential-url': rb'https?://[^\s/@]+:[^\s/@]+@',
    'secret-assignment': rb'(?i)(?:api[_-]?key|client[_-]?secret|password|access[_-]?token)\s*[:=]\s*[\x22\x27][A-Za-z0-9_+/=-]{16,}[\x22\x27]',
}
BLOCKED = ('.venv/', 'node_modules/', '.tools/', 'data/real/raw/',
           'reports/browser/', 'reports/lighthouse/', '.ssh/', '.aws/')
findings = []
paths = subprocess.check_output(['git', 'ls-files', '-z']).decode().split('\0')
count = 0
for name in filter(None, paths):
    path = PurePosixPath(name)
    if (name.startswith(BLOCKED) or (path.name.startswith('.env') and path.name != '.env.example')
            or path.suffix.lower() in {'.pem', '.key', '.p12', '.pfx', '.log'}
            or (name.startswith('scripts/local.') and path.suffix == '.plist')
            or (name.startswith('data/derived/') and name != 'data/derived/ghostmiles.sqlite')):
        findings.append((name, 'local-only or credential filename'))
    mode = subprocess.check_output(['git', 'ls-files', '-s', '--', name]).split()[0]
    if mode == b'120000':
        findings.append((name, 'symlink needs explicit review'))
        continue
    content = subprocess.check_output(['git', 'show', ':'+name])
    count += 1
    if len(content) >= 50*1024*1024:
        findings.append((name, 'large object needs explicit review'))
    for rule, pattern in PATTERNS.items():
        if re.search(pattern, content):
            findings.append((name, rule))
for name, rule in findings:
    print(f'BLOCKED: {name} ({rule})')
print(f'Checked {count} staged files; {len(findings)} findings. Values are never printed.')
sys.exit(bool(findings))
