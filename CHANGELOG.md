# Historial técnico

[Inicio](README.md) · [Inventario](docs/inventario.md) · [Resultados](tests/README.md)

## 2026-12-29 · Línea base documentada

| Etapa | Cambio y motivo | Evidencia de salida |
|---|---|---|
| Plataforma | Se conservaron la VM y el NAS, y se añadieron siete CT sin privilegios. Se separó el catálogo por consumo y forma de acceso | [Presupuesto de memoria y disco](docs/arquitectura.md) |
| Nube | La raíz creció de 24 a 240 GiB. Se asignaron 200 GiB a la cuenta ordinaria y se limitó la publicación privada a Nextcloud | [Lectura de ext4 y rutas HTTPS](tests/README.md) |
| Red local | Se añadió la entrada de PairDrop por Wi-Fi y se aisló el problema de conectividad de Android. Se retiró el acceso auxiliar al finalizar | [Diagnóstico y recepción](tests/README.md) |
| Datos | Se ajustó el registro de recuperación de InnoDB de 96 a 128 MiB, se actualizaron los metadatos MIME y se definió la ventana de mantenimiento | [Carga en 17 partes y comprobaciones](tests/segunda-ronda.md) |
| Documentos | Se registraron diferencias entre conversión de contenido y conservación de formato | [Exportaciones y resumen de páginas](tests/tercera-ronda.md) |
| Diagnóstico | Se permitió el nombre local exacto de autodiagnóstico de la nube. Se comparó el resultado con la ruta HTTPS | [Detalle de los dos avisos](tests/cuarta-ronda.md) |
| Interfaz | Se conectó el botón de DOCX al motor del PC y se completó el ciclo de un CV sin cambiar la configuración del editor | [Descargas, historial y huellas](tests/quinta-ronda.md) |

Los informes intermedios conservan las observaciones realizadas antes de las correcciones. Para repetir el recorrido actual de Word a PDF consulta la [preparación de la estación](scripts/README.md).
