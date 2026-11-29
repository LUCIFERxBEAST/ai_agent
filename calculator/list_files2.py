import os
for f in sorted(os.listdir('.')):
    p = os.path.join('.', f)
    print(f, '->', 'DIR' if os.path.isdir(p) else 'FILE')
