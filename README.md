# Render de vídeo no GitHub Actions

Renderiza os quadros 3D de um vídeo em 20 máquinas ao mesmo tempo. Cada push na branch `teste-render` inicia o trabalho. Os quadros prontos ficam nos artefatos da execução por 1 dia.

- `cena/cena.py`: a cena, em Blender (`bpy`)
- `cena/lotes.py`: a lista de quadros e a divisão entre as máquinas
- `cena/tex/`: texturas
