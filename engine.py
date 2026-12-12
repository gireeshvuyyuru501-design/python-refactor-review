import ast
import difflib


def run(data):
    source = data['source']
    lines = source.splitlines(True)
    edits = {}
    for node in ast.walk(ast.parse(source)):
        if not isinstance(node, ast.Compare) or len(node.ops)!=1:
            continue
        right = node.comparators[0]
        if not isinstance(right, ast.Constant) or right.value is not None:
            continue
        if node.left.end_lineno != right.lineno:
            continue
        line = lines[right.lineno-1].encode()
        start, end = node.left.end_col_offset, right.col_offset
        token = line[start:end].strip()
        if token in (b'==',b'!='):
            edits.setdefault(right.lineno-1,[]).append((start,end,b' is ' if token==b'==' else b' is not '))
    revised = lines.copy()
    for index, replacements in edits.items():
        line = lines[index].encode()
        for start,end,operator in sorted(replacements,reverse=True):
            line = line[:start]+operator+line[end:]
        revised[index] = line.decode()
    ast.parse(''.join(revised))
    diff = list(difflib.unified_diff(lines,revised,'original.py','proposed.py'))
    return dict(summary=f'{len(edits)} lines to review',metrics={'Edited lines':len(edits)},
                details=[line.rstrip() for line in diff])
