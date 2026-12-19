"""Create an anonymous source packet for a fresh review session."""
from pathlib import Path
import re,sys
root=Path('paper')
def expand(stem):
    s=(root/(stem.removesuffix('.tex')+'.tex')).read_text(encoding='utf8')
    return re.sub(r'\\input\{([^}]+)\}',lambda m:expand(m[1]),s)
s=expand('main')
s=re.sub(r'\\author\{.*?(?=\\begin\{document\})','',s,flags=re.S)
s=s.replace('https://github.com/azoury/duplex-interference-diagnosis','[masked]')
assert all(a not in s.lower() for a in ['liuxu','azoury','beijing university of posts'])
p=Path('blind'+str(int(sys.argv[1])));p.mkdir(exist_ok=True)
(p/'paper.txt').write_text(s,encoding='utf8')
print(p,len(s))
