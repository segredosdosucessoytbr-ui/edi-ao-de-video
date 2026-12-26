# Render de vídeo no GitHub Actions

Renderiza os quadros 3D de um vídeo em várias máquinas ao mesmo tempo (5, o que esta conta usou em paralelo no teste). Cada push na branch `teste-render` inicia o trabalho. No fim, os quadros prontos vão para a branch `quadros`, que é substituída a cada execução.

- `cena/cena.py`: a cena, em Blender (`bpy`)
- `cena/lotes.py`: a lista de quadros e a divisão entre as máquinas
- `cena/tex/`: texturas
