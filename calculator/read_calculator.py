import os

for f in ['calculator/main.py', 'calculator/tests.py', 'calculator/README.md', 'calculator/pkg/__init__.py']:
    if os.path.exists(f):
        print(f'=== {f} ===')
        with open(f) as fp:
            print(fp.read())
    else:
        print(f'{f} NOT FOUND')