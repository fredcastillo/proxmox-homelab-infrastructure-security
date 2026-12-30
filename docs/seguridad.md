# Seguridad y límites de confianza

[Inicio](../README.md) · [Red y recursos](arquitectura.md) · [Operación](operacion.md) · [Criterios de publicación](../SECURITY.md)

## Qué se protege

Los activos prioritarios son los documentos personales, las sesiones de acceso a la nube, los archivos del NAS y la administración del hipervisor. Abrir un PDF de ejemplo en la LAN y autorizar una sesión sobre archivos personales tienen consecuencias distintas. El diseño reserva el acceso remoto para la nube y utiliza datos de ensayo en las interfaces locales sin cifrado.

![Recorrido del cliente por Serve, Apache y Nextcloud](../images/acceso.svg)

## Del dispositivo a la sesión

1. **Transporte.** El PC o Android se conecta a la red privada y utiliza el nombre DNS completo de la nube. [Tailscale Serve](https://tailscale.com/docs/features/tailscale-serve) presenta el servicio HTTPS. El certificado tiene un nombre visible en los registros públicos de transparencia. El laboratorio no emplea Funnel, rutas de subred ni nodo de salida.
2. **Destino.** Apache restringe el nombre, esquema, identidad y direcciones de los clientes en esta aplicación. El control se aplica en el destino. La política general de la red de Tailscale se mantuvo sin cambios.
3. **Aplicación.** Nextcloud interpreta los encabezados de su [proxy de confianza](https://docs.nextcloud.com/server/stable/admin_manual/configuration_server/reverse_proxy_configuration.html). El proxy admitido es local. La cuenta diaria carece de administración y utiliza contraseña y TOTP.
4. **Datos.** El espacio de la nube está separado del volumen de Samba. La cuenta tiene una cuota de 200 GiB. El servidor también necesita espacio para versiones, papelera, índices, datos del sistema y registros.

### Por qué se ajustó el diagnóstico local

El cliente autorizado recibía el resultado esperado en 14 rutas. El autodiagnóstico de la aplicación intentaba acceder desde el propio invitado. Se añadió el destino exacto `127.0.0.1:8080` a `trusted_domains`. Apache ya escuchaba allí. La dirección identifica el servidor al que se dirige la consulta local y no otorga confianza a una subred de proxies.

La [medición del cambio](../tests/cuarta-ronda.md) terminó con 57 controles correctos, nueve informativos y dos avisos. La consulta local HTTP carecía de HSTS mientras que la entrada HTTPS sí presentaba la cabecera. El otro aviso correspondía a errores históricos agrupados en un minuto. Para investigar una recurrencia hay que comparar fechas nuevas, estado de cron y tareas en cola, conservando el registro.

## Matriz de riesgos y controles

| Riesgo | Control observado | Señal que conviene vigilar |
|---|---|---|
| El portal se convierte en una vía de administración | Ocho enlaces estáticos sin credenciales de control del nodo | Un cambio de configuración incorpora un token, un socket privilegiado o un vínculo de administración |
| Un invitado alcanza datos ajenos | LXC sin privilegios, filtros por invitado, sin montajes nuevos de Samba y SSH de invitado desactivado | Nuevos puntos de montaje o interfaces, cambios de privilegios y servicios en escucha |
| Un archivo de análisis expone un secreto en el panel | Acción fija con OliveTin, lectura limitada y resumen de Gitleaks sin valor ni nombre de archivo | Errores de lectura, ficheros fuera del límite de 10 MB o cambios en los permisos de salida |
| La automatización sale del entorno de ensayo | Inventario de Semaphore limitado a `localhost` | Un destino remoto, una credencial externa o una plantilla nueva |
| Un navegador contacta con el conversor desde otra página | Bucle local, origen y sesión comprobados, un proceso de conversión simultáneo y límites de tamaño | Recursos cuya huella no coincide, peticiones denegadas o conversiones atascadas |
| Una aplicación local queda accesible tras la sesión | Servicio de conversión con duración limitada y acceso auxiliar de PairDrop retirado tras usarlo | Procesos de escucha y reglas que sobreviven al cierre |
| Avería o agotamiento del HDD | Medición separada de datos, metadatos, sistema de archivos y cuota | Crecimiento sostenido, errores de E/S y consumo simultáneo de intercambio |

Los CT comparten kernel. `nesting` y `keyctl` se habilitaron en los invitados nuevos. Hay que valorar su necesidad por contenedor al reproducir el montaje. La separación por CT reduce el alcance de ciertas incidencias y mantiene dependencias comunes en el anfitrión.

## Cómo interpretar una comprobación

| Petición | Respuesta esperada | Interpretación |
|---|---|---|
| Acceso y estado de la nube | 200 y cabeceras previstas | El servicio responde a través del nombre HTTPS |
| PROPFIND anónimo de WebDAV | 401 | El protocolo solicita autenticación |
| Marcadores de datos | 404 | Esas rutas concretas no entregan el marcador |
| Descubrimiento de calendarios y contactos | 301 | Redirección al endpoint DAV en el mismo dominio |

[Consulta de las 14 rutas](../scripts/comprobar-nube.ps1) · [Detalle de resultados](../tests/README.md) · [Controles del conversor](../tests/quinta-ronda.md)

## Si un cliente se pierde

1. Desde un dispositivo de confianza, revoca en Tailscale el equipo perdido y revisa las sesiones y los accesos de aplicación en Nextcloud.
2. Retira su autorización local de la nube. Conserva hora, motivo e identificador en un registro privado.
3. Revisa la actividad posterior a la pérdida. Cambia las credenciales potencialmente expuestas y valida de nuevo el acceso del dispositivo que conservas.
4. Registra en la documentación pública solo el control afectado y la medida correctora. No incluyas registros de sesión ni capturas del panel de dispositivos.
