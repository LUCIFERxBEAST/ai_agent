import os
for f in sorted(os.listdir('calculator')):
    print(f, '->', 'DIR' if os.path.isdir(os.path.join('calculator', f)) else 'FILE')