import os, glob, re

d = r'd:/Prediction Website/templates'
files = glob.glob(os.path.join(d, '*.html'))

for f in files:
    if 'feedback.html' in f:
        continue
    
    with open(f, 'r', encoding='utf-8') as file:
        content = file.read()
        
    pattern = re.compile(r'(<li(?: class="active")?><a href="/care">Care Plan</a></li>)')
    new_content, count = pattern.subn(r'\1\n                <li><a href="/feedback">Feedback</a></li>', content)
    
    if count > 0:
        with open(f, 'w', encoding='utf-8') as file:
            file.write(new_content)
        print(f"Patched {f}")
