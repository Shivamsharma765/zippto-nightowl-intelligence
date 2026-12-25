"""Compare the fast client with the verified Python app without a browser."""
import ast, json, runpy, subprocess
from pathlib import Path

env=runpy.run_path('tests/test_chat.py')
cases=[]
tree=ast.parse(Path('tests/test_chat.py').read_text(encoding='utf8'))
for node in (item for fn in ast.walk(tree) if isinstance(fn,ast.FunctionDef) and fn.name in ('test_supported','test_rejections') for item in ast.walk(fn)):
    if isinstance(node,ast.For) and isinstance(node.iter,ast.List):
        for value in node.iter.elts:
            if isinstance(value,ast.Tuple) and all(isinstance(v,ast.Constant) for v in value.elts):
                cases.append(ast.literal_eval(value))
            elif isinstance(value,(ast.Constant,ast.BinOp)) and isinstance(node.target,ast.Name) and node.target.id=='q':
                cases.append([ast.literal_eval(value) if isinstance(value,ast.Constant) else 'x'*351,None])
for city in env['frame'].city.unique():
    for band in ('Night','Day'):
        for week in range(1,9):
            for metric in ('orders','net GMV','CM per order','AOV','refund rate','on time rate'):
                q=f'{city} {band} {metric} week {week}'
                cases.append([q,env['ask'](q)['answer'].split(' · ')[1]])
for k,v in env['book']['qa'].items():
    cases.append([k,v['answer'].replace(' / ','\n')])
subprocess.run(['node','tests/fast.mjs'],input=json.dumps(cases),text=True,check=True)
