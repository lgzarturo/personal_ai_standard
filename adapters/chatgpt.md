# ChatGPT

1. En **Configuración → Personalización → Instrucciones personalizadas**,
   activa la personalización y añade la
   [instrucción base permanente](README.md#instrucción-base-permanente).
2. En un **Proyecto** que tenga instrucciones propias, incorpora allí el
   bloque base. Las instrucciones del proyecto tienen precedencia sobre
   las instrucciones personalizadas.
3. Si tu cuenta tiene **Skills**, [genera `pais.zip`](README.md#exportar-e-instalar-la-skill).
   En **Skills → Add → Upload from your computer**, selecciona el ZIP
   si la interfaz admite ese formato y espera el resultado de la revisión.
   La disponibilidad depende del plan
   y de los permisos del espacio de trabajo.
4. Abre un chat nuevo. Para consultar los documentos completos cuando
   Skills no esté disponible, añádelos como fuentes del proyecto o adjuntos.
   Para actualizar el ZIP de la skill más adelante, ejecuta
   `package-skill.py pais.zip --force` desde tu copia local de PAIS.

[Instrucciones personalizadas](https://help.openai.com/en/articles/8096356-chatgpt-custom-instructions) ·
[Proyectos](https://help.openai.com/en/articles/10169521-projects-in-chatgpt) ·
[Skills en ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt)
