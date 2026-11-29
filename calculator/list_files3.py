import os
for d in ['calculator', 'functions']:
    print(f'=== {d} ===')
    for f in sorted(os.listdir(d)):
        p = os.path.join(d, f)
        print(f, '->', 'DIR' if os.path.isdir(p) else 'FILE')
