import os, re
frontend_dir = r'c:\Users\abdoa\Desktop\moroccan-accident-prevention\web\frontend'

regions_html_all = """<option value="">All regions</option>
                    <option value="Casablanca-Settat">Casablanca-Settat</option>
                    <option value="Rabat-Salé-Kénitra">Rabat-Salé-Kénitra</option>
                    <option value="Marrakech-Safi">Marrakech-Safi</option>
                    <option value="Fès-Meknès">Fès-Meknès</option>
                    <option value="Tanger-Tétouan-Al Hoceïma">Tanger-Tétouan-Al Hoceïma</option>
                    <option value="Souss-Massa">Souss-Massa</option>
                    <option value="Oriental">Oriental</option>
                    <option value="Béni Mellal-Khénifra">Béni Mellal-Khénifra</option>
                    <option value="Drâa-Tafilalet">Drâa-Tafilalet</option>
                    <option value="Guelmim-Oued Noun">Guelmim-Oued Noun</option>
                    <option value="Laâyoune-Sakia El Hamra">Laâyoune-Sakia El Hamra</option>
                    <option value="Dakhla-Oued Ed-Dahab">Dakhla-Oued Ed-Dahab</option>"""

regions_html_no_all = regions_html_all.replace('<option value="">All regions</option>\n                    ', '')

# dashboard and map have "All regions"
for f_name in ['dashboard.html', 'map.html']:
    path = os.path.join(frontend_dir, f_name)
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # In map.html it might have been translated to "All" (from "Toutes") but we changed it to "All regions" in our previous replace?
    # Wait, in map.html the label was `<option value="">Toutes</option>` which got translated to `<option value="">All</option>`
    content = re.sub(r'<option value="">(?:All|All regions|Toutes|Toutes les régions)</option>[\s\S]*?(?=</select>)', regions_html_all + '\n                ', content)
    
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)

# predictions.html doesn't have "All regions"
path = os.path.join(frontend_dir, 'predictions.html')
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()
content = re.sub(r'<option value="Casablanca-Settat">Casablanca-Settat</option>[\s\S]*?(?=</select>)', regions_html_no_all + '\n                            ', content)
with open(path, 'w', encoding='utf-8') as f:
    f.write(content)

print('Regions fixed!')
