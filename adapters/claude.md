# Claude

1. En **Settings → Your Claude → Instructions**, añade la
   [instrucción base permanente](README.md#instrucción-base-permanente).
   En la configuración anterior, busca **Instructions for Claude** en
   **Settings → Account**.
2. En **Customize → Skills**, si la función está habilitada, carga
   [`pais-claude.zip`](README.md#exportar-e-instalar-la-skill) y activa la
   skill. Usa una sesión nueva para comprobar que Claude la selecciona para
   una tarea pertinente.
3. Usa **Set project instructions** para el contexto de un proyecto
   concreto. Si la skill no está disponible, añade los archivos de PAIS
   necesarios a **Project knowledge** o adjúntalos al chat.
   Para actualizar el ZIP de la skill más adelante, ejecuta
   `package-skill.py pais-claude.zip --claude --force` desde tu copia local.

[Personalización de Claude](https://support.claude.com/en/articles/10185728-understanding-claude-s-personalization-features) ·
[Proyectos en Claude](https://support.claude.com/en/articles/9519177-how-can-i-create-and-manage-projects) ·
[Skills personalizadas](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills)
