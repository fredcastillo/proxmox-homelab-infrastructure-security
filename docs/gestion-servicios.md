# Gestión de servicios y respuesta a incidentes

[Inicio](../README.md) · [Comandos](operacion.md) · [Inventario](inventario.md) · [Manual](servicios.md)

El objetivo operativo del laboratorio es poder abrir un archivo desde fuera de casa sin depender del editor de CV ni del resto de utilidades. Para decidir qué recuperar primero se usa el impacto sobre la información y sobre quien necesita utilizarla. Las prioridades son una guía de intervención. No se han medido porcentajes de disponibilidad ni tiempos contractuales de recuperación.

## Catálogo y dependencia mínima

| Servicio | Qué necesita | Cuándo darlo por disponible |
|---|---|---|
| Homepage | Portal, ruta del PC, web | Carga el panel y se muestran las ocho tarjetas |
| OmniTools | Portal y navegador | El CSV contiene la cabecera y las filas de la muestra |
| BentoPDF | Portal, recursos verificados y motor local para DOCX | Abre el PDF descargado y se conservan texto y páginas |
| OliveTin y Gitleaks | Carpeta de lectura, acción fija y destino de resumen | La hora del resumen corresponde al nuevo análisis |
| PairDrop | Señalización accesible en ambos clientes y canal WebRTC | El receptor acepta y abre el archivo previsto |
| Tailscale | Clientes conectados, DNS privado y Serve | El cliente resuelve el nombre de la nube y valida TLS |
| Nextcloud | CT de nube, Apache, PHP, base de datos y espacio | Se puede iniciar sesión, leer y recuperar una muestra |
| Semaphore | Aplicación, SQLite, Ansible e inventario | El inventario contiene solo el invitado y `uname -s` devuelve `Linux` |
| Reactive Resume | Aplicación, PostgreSQL, Redis y almacenamiento | El borrador reaparece al iniciar sesión y el PDF abre |
| UpSnap | Servicio web y permisos de grupo | La ruta de salud responde 200 y la consulta ICMP local está habilitada |

## Prioridades de atención

| Nivel | Ejemplo | Primera actuación | Criterio de cierre |
|---|---|---|---|
| P1 · Integridad o exposición | Errores de escritura, disco inestable o sesión comprometida | Detener escrituras no esenciales o revocar la sesión afectada. Preservar evidencias. | Alcance identificado, riesgo contenido y datos validados antes de reabrir |
| P2 · Servicio esencial | Nube inaccesible y almacenamiento sano | Comprobar si falla un cliente o todos. Seguir DNS, TLS, CT y aplicación | El cliente vuelve a abrir y descargar el archivo de referencia |
| P3 · Función local | Fallo de conversión, panel o exportación | Comprobar motor, invitado, recursos y archivo sintético | Se repite la tarea y se valida la salida |
| P4 · Mejora | Ajuste de diseño, capacidad o guía | Documentar coste, dependencia y reversión | Cambio revisado y guía coherente con el resultado |

## Procedimientos de diagnóstico

### La nube dejó de responder fuera de casa

1. Confirma que el nodo y el CT de la nube están encendidos. Tras reiniciar el nodo se requiere arranque manual de los invitados nuevos.
2. Verifica Tailscale en el cliente y abre el nombre HTTPS completo. Si falla la resolución, comprueba la conexión privada antes de revisar PHP.
3. Desde la estación autorizada utiliza [comprobar-nube.ps1](../scripts/comprobar-nube.ps1). Anota la primera ruta que difiere del resultado previsto y la hora.
4. Si TLS responde y la aplicación falla, comprueba `occ status`, base de datos, cron y espacio libre según la [guía de operación](operacion.md). Nunca desactives la validación del certificado para completar el diagnóstico.
5. Tras recuperar el acceso, abre una carpeta y descarga un documento de prueba. Cierra el incidente cuando se haya completado la tarea original.

### El portal abre y una tarjeta falla

El panel muestra enlaces independientemente del estado de cada CT. Comprueba el invitado y, si está apagado, confirma que queda memoria antes de iniciarlo. Si fallan varias tarjetas comprueba la ruta al puente. Si solo falla la nube, comprueba Tailscale. Si Android no llega a PairDrop, distingue acceso a la página, señalización y recepción del archivo. El [caso de red](../tests/README.md) incluye el contador de entrada y el trayecto alternativo utilizado.

### La memoria disponible baja al exportar

Consulta `free -m` y `vmstat 2 5`. Si crecen a la vez los movimientos de intercambio y la espera de E/S, evita iniciar más trabajos. Deja finalizar escrituras, guarda el borrador y apaga ordenadamente el invitado bajo demanda que ya no se utilice. Repite la misma medición. El intercambio ocupado por sí solo no justifica reiniciar el anfitrión.

### Hay cuota disponible y falla la subida

Comprueba en orden la cuota de usuario, el espacio de ext4, los porcentajes de datos y metadatos del pool, y el tipo de cliente. Una carga de formulario y una carga WebDAV por partes recorren límites distintos. Compara con una muestra pequeña y luego con la [transferencia de 17 partes](../tests/segunda-ronda.md). No borres el directorio de datos, la papelera o bloques de LVM para liberar capacidad sin identificar primero la causa.

## Revisiones recomendadas

| Cuándo | Qué revisar | Registro útil |
|---|---|---|
| Tras arrancar | Pool, invitados requeridos y cuenta de uso diario | Perfil encendido y disponibilidad desde el cliente |
| Antes de una carga intensa | RAM disponible, actividad del HDD y trabajos en curso | Hora y lectura anterior |
| Semanalmente | Crecimiento de datos y metadatos, avisos nuevos, cron, espacio y certificados | Tendencia y primera aparición de errores |
| Después de actualizar una aplicación | Versiones, rutas, permisos y transacción de usuario | Resultado anterior y posterior, captura depurada y decisión de conservar o revertir |

## Cambios y recuperación

Para cambiar una imagen, registra su versión y digest, identifica sus volúmenes y determina si se migra el esquema de datos. Actualiza una función cada vez. Si falla la comprobación convenida, detén el despliegue. Volver a la imagen anterior solo es razonable si sigue siendo compatible con los datos. Una reducción del volumen de la nube requeriría migración.

**Recuperación propuesta para un fallo de disco.** Hace falta un destino independiente y una copia coherente antes de comprometer un plazo. El [inventario de persistencia](operacion.md) distingue archivos, configuración y bases de datos. Para Nextcloud deben conservarse conjuntamente la configuración, los datos, los componentes personalizados y la base de datos según la [guía del proyecto](https://docs.nextcloud.com/server/stable/admin_manual/maintenance/backup.html). Para Samba hay que conservar identidades y permisos además de archivos. El diseño actual depende de un solo HDD.

Una restauración debe hacerse primero en un entorno aislado. Verifica lectura, permisos, consistencia de la base y una descarga antes de dirigir clientes al entorno recuperado. Registra cuándo se generó la copia, el último dato recuperable y la duración real de la restauración. Son las mediciones necesarias para estimar pérdida de datos y tiempo de interrupción.

## Plantilla para registrar una intervención

```text
Fecha y zona horaria
Servicio y versión
Síntoma informado y alcance
Último cambio conocido
Medición anterior
Acción y criterio de reversión
Medición posterior y tarea verificada
Evidencia anonimizada
Responsable y fecha de cierre
```
