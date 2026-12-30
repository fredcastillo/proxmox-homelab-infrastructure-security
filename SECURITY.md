# Publicación segura del laboratorio

[Inicio](README.md) · [Controles de la instalación](docs/seguridad.md) · [Revisión del paquete](scripts/README.md)

Este árbol contiene documentación, diagramas, capturas depuradas y código de comprobación. Los scripts reciben los destinos del laboratorio por parámetros. El portal visual `index.html` utiliza archivos locales. Las insignias remotas del README comunican versiones del inventario, sin consultar el estado del nodo.

## Antes de compartir una revisión

1. Inspecciona el cambio con `git status --short`, `git diff --cached --stat` y `git diff --cached --check`. Examina también el contenido de cada archivo nuevo.
2. Comprueba las capturas a tamaño completo. Revisa barra de direcciones, nombres de equipo, correos, sesiones, rutas locales, QR y registros. Las huellas solo verifican la identidad de cada imagen.
3. Ejecuta `python -I -X utf8 scripts/verificar-repo.py`. Revisa cualquier coincidencia y evita publicar inventarios originales, archivos de entorno, claves, bases, volúmenes o material de acceso.
4. Si se utiliza un analizador de secretos sobre una copia de trabajo, comprueba su alcance y límites. Revisa por separado el historial si se pretende compartir un repositorio Git existente.
5. Exporta únicamente el árbol comprobado. Descomprime el archivo en otra carpeta, repite la validación y abre el recorrido visual. Mantén el manual de uso privado fuera del paquete.

## Comunicar un problema

Para un error documental basta con indicar el archivo, la sección y una descripción reproducible con ejemplos ficticios. Si la observación contiene datos sensibles, usa un canal privado con el [autor](https://github.com/fredcastillo). Evita publicar valores completos, volcados de configuración o una sesión capturada.

Si aparece una credencial expuesta, revócala en origen y sustituye las referencias que dependan de ella. Revisar el historial, los archivos distribuidos y las sesiones activas forma parte de la corrección. Eliminar el valor del último documento por sí solo deja las versiones anteriores accesibles.
