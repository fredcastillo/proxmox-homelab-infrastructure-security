# Conversión de documentos, exportaciones por API y diagnóstico de la nube

[Inicio](../README.md) · [Resultados por servicio](README.md) · [Guía de uso](../docs/servicios.md) · [Segunda ronda](segunda-ronda.md)

## Estado del laboratorio

El portal, OmniTools y las dos páginas de conversión de BentoPDF respondieron con HTTP 200. La verificación HTTPS de la nube volvió a superar las 14 comprobaciones. El editor de CV se encendió para la prueba y se dejó apagado, como estaba al inicio. No se modificó el acceso de PairDrop, el NAS, la máquina virtual, el router ni la política de Tailscale.

| Medición del nodo | Antes | Después de apagar el editor |
|---|---:|---:|
| Memoria disponible | 2 201 MiB | 2 207 MiB |
| Intercambio en uso | 1 091 MiB | 1 110 MiB |
| Datos del pool | 7,25 % | 7,25 % |
| Metadatos del pool | 0,48 % | 0,48 % |

Son dos lecturas puntuales. Se mantienen bajo demanda la automatización, el editor y el encendido remoto.

## Documentos con BentoPDF

Se volvió a utilizar el [servidor local con verificación de recursos](segunda-ronda.md). Las muestras son ficticias. El PDF inicial incluía dos páginas, dos títulos en negrita, acentos y dos tablas de dos filas por dos columnas.

1. El navegador aceptó el PDF de 9 951 bytes y mostró dos páginas. Se pulsó **Convertir a DOCX**. Aunque se agotó el tiempo de espera del control del navegador, el archivo se descargó.
2. El DOCX de 37 254 bytes se abrió como documento de Word y como archivo ZIP íntegro. Se compararon todos los textos normalizando los espacios y se comprobaron las ocho celdas en su orden. Los títulos conservan negrita y acentos. **Los cuatro párrafos pasaron a dos**. Hay que revisar el diseño antes de entregar el documento.
3. En **Word a PDF**, el navegador aceptó el DOCX original. La página seguía en el 69 % durante la carga de LibreOffice en tres comprobaciones separadas. No se obtuvo un PDF web durante el ensayo. La prueba de origen local se cerró sin dejar un servicio en segundo plano.
4. Se tomó el DOCX descargado de BentoPDF y se ejecutó [el conversor local](../scripts/convertir.cjs). El primer intento superó el límite de 90 segundos. Al ampliar la espera a cinco minutos por proceso y repetir, se obtuvo un PDF de 10 033 bytes. Las dos páginas conservaron todas las palabras en el mismo orden que el PDF inicial. No se verificó una reproducción exacta de la maquetación.

| Salida | SHA-256 de esta ejecución |
|---|---|
| DOCX desde el navegador | `6a0e95f757913bd2e4f35292f4560949debea54195b8f09320e9d8090accf501` |
| PDF obtenido localmente del DOCX web | `b0597700b4c764f1f6212bc622baff0c993e02ae5332e164a2d938117187a446` |

Las huellas identifican los archivos concretos de la prueba. Para repetir la comprobación con un nuevo archivo conviene comparar estructura y contenido, ya que los metadatos pueden cambiar. El [ensayo automático](../scripts/ensayar-documentos.py) y las [imágenes de referencia](README.md) muestran la prueba independiente de los motores.

## Editor de CV

Se comprobó que la portada en español cargaba con enlaces de acceso y registro. Se trabajó con un perfil ficticio en una instancia temporal de la misma imagen, con su propia base de datos y caché, sin publicar puertos ni montar volúmenes existentes.

- Registro, sesión, creación, edición y lectura de un CV privado completados.
- Se guardó una versión con nombre y se encontró en el historial. Tras salir y volver a iniciar sesión, el título editado seguía allí y la publicación permanecía desactivada.
- Se solicitó cada formato por la API de exportación. Los cinco devolvieron HTTP 200. Los tres archivos de oficina recibidos se comprobaron de nuevo en la estación. Sus huellas coincidieron con las del servidor.
- Al terminar se cerró sesión, quedaron cero contenedores de ensayo y la instalación original devolvió HTTP 200. El CT se apagó de forma ordenada.

| Formato | Bytes | Comprobación de contenido |
|---|---:|---|
| JSON | 5 276 | JSON válido y título editado |
| Markdown | 134 | Título editado |
| DOCX | 9 986 | ZIP íntegro y XML con nombre, título y resumen |
| ODT | 2 807 | ZIP íntegro y XML con nombre, título y resumen |
| PDF | 12 121 | Una página con nombre, título y resumen |

Para reproducirlo, usa el [ensayo de API](../scripts/ensayar-cv-api.sh) en el invitado de laboratorio que ya tenga las tres imágenes. El script informa tamaños y huellas. La extracción de texto en la estación se hizo por separado con un lector de PDF y los XML de los documentos. El recorrido completo por los botones del editor se documenta en la [prueba de edición](quinta-ronda.md). La LAN conserva HTTP para material ficticio.

```bash
bash scripts/ensayar-cv-api.sh --ensayo-aislado
```

## Nextcloud y acceso privado

Se comprobó Nextcloud 35.0.4 sin modo de mantenimiento ni actualización pendiente de base de datos. La cuenta diaria no pertenece al grupo de administración, tiene TOTP activo y una cuota de 214 748 364 800 bytes. El volumen mostraba 224 GiB disponibles en la lectura redondeada. La última tarea de cron se había ejecutado 130 segundos antes.

El diagnóstico de Nextcloud devolvió **50 comprobaciones satisfactorias, 13 informativas y 5 advertencias**. Se conservó la configuración de acceso.

| Advertencia | Contraste realizado |
|---|---|
| Protección del directorio de datos | Los datos están fuera del árbol web. Las dos rutas comprobadas para el marcador devolvieron 404. |
| Mapas de fuentes de JavaScript | El mapa respondió con 200 desde la estación autorizada. |
| Módulos de JavaScript | El archivo de prueba respondió con 200 y tipo MIME de JavaScript. |
| Proveedores OCM y OCS | Los dos respondieron con HTTP 200 y JSON. |
| Errores en el registro | Se identificaron 66 entradas `NoUserException` de cron al buscar una carpeta de usuario, agrupadas en el mismo minuto. Ninguna figuraba con la cuenta diaria como usuario directo. En la muestra revisada no se repitieron en los 152 minutos siguientes. No se determinó qué cuenta las originó. |

Las consultas externas confirman las rutas probadas desde la estación. En esa medición el autodiagnóstico aún mostraba los cinco avisos. La [medición posterior](cuarta-ronda.md) registra cómo se pasó a dos. Si vuelven a aparecer errores de cron, revisa la tarea y el usuario de origen antes de cambiar la configuración. No se borraron registros ni se amplió el acceso para silenciar avisos.
