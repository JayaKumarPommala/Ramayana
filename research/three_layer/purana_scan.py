"""Find Oṃ headings for manual review. Run against vishvAsa/purANam at REV.
python research/three_layer/purana_scan.py PATH_TO_CHECKOUT > data/verse-register/purana_candidates.json
"""
import json, re, sys
from pathlib import Path

REV = '694a77b2e44f965231be37ef503c31fcd6460980'
ROOTS = """agni-purANam/sarva-prastutiH shaivam/shiva-purANam shaivam/linga-purANam
shaivam/vAmana-purANam shAktam/devI-bhAgavatam shAktam/kAlikA-purANam
skanda-purANam/sarva-prastutiH mArkaNDeya-purANam vAyu-purANam
brahmANDa-purANam/sarva-prastutiH brahma-purANam mudgala-purANam saura-purANam""".split()
BLOCK = re.compile(r'<summary>मूलम्</summary>(.*?)</details>', re.S)

def scan(root):
    result = dict(revision=REV, scope=[], candidates=[])
    for prefix in ROOTS:
        folder = root / prefix
        if not folder.is_dir():
            raise FileNotFoundError(prefix)
        paths = sorted(folder.rglob('*.md'))
        files = blocks = hits = 0
        for path in paths:
            text = path.read_text(encoding='utf8')
            for i, match in enumerate(BLOCK.finditer(text), 1):
                files += int(i == 1)
                blocks += 1
                value = ' '.join(match[1].split())
                token = re.search('ॐ|ओं', value)
                if not token:
                    continue
                hits += 1
                preview = value[token.start():token.start()+94]
                result['candidates'].append([path.relative_to(root).as_posix(),
                    text.count('\n', 0, match.start())+1, i, preview])
        result['scope'].append([prefix, len(paths), files, blocks, hits])
    if sum(row[4] for row in result['scope']) != len(result['candidates']):
        raise ValueError('Candidate count mismatch')
    return result

if __name__ == '__main__':
    print(json.dumps(scan(Path(sys.argv[1])), ensure_ascii=False, indent=2))
