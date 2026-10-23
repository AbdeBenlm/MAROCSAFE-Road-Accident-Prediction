import os
import re

d = 'web/frontend'
for f in os.listdir(d):
    if f.endswith('.html'):
        p = os.path.join(d, f)
        with open(p, 'r', encoding='utf-8') as file:
            content = file.read()
        
        # Replace language toggle html
        content = re.sub(r'<div class="lang-toggle" id="langToggle">.*?</div>', 
            '<div class="lang-toggle" id="langToggle"><button class="btn" data-lang="en">EN</button><button class="btn" data-lang="fr">FR</button></div>', 
            content)
        
        with open(p, 'w', encoding='utf-8') as file:
            file.write(content)
print('HTML toggle updated')
