# HomeInventory

HomeInventory ayuda a familias, talleres y pequeños grupos a saber qué objetos tienen, dónde están y quién los tiene prestados.

El catálogo se organiza en espacios privados con participantes, lugares, contenedores y objetos. El propietario puede compartir una ficha pública mediante un enlace y retirarla en cualquier momento. Solo se muestran el título y la descripción que el propietario introduce para esa ficha. Las etiquetas QR siguen requiriendo iniciar sesión y tener acceso al espacio.

[English](README.md) · [Русский](README-ru.md) · [Despliegue](docs/DEPLOYMENT.md) · [Plan de desarrollo](docs/ROADMAP.md) · [Respuesta a la auditoría](docs/AUDIT-RESPONSE.md) · [Resultados](docs/VALIDATION.md)

## Videotutorial · Tu primer catálogo

[![Descargar el tutorial de HomeInventory con narración en inglés y ruso, 06:40](docs/tutorial/cover.jpg)](docs/tutorial/homeinventory.mp4?raw=true)

[**Descargar el MP4**](docs/tutorial/homeinventory.mp4?raw=true) · [Capítulos y transcripción en inglés](docs/tutorial/README.md) · [Descargar el reproductor para el navegador](docs/tutorial/player.html?raw=true)

En 6 minutos y 40 segundos aprenderás a organizar el equipo fotográfico familiar, localizar una cámara por su código QR, registrar un préstamo y una devolución, publicar una ficha y trasladar el catálogo con sus fotos.

El vídeo muestra la aplicación en inglés. En el paso 3 verás cómo cambiar de **English** a **Русский** y volver al inglés. Hay narración y subtítulos en inglés y ruso. El idioma predeterminado es el inglés.

En VLC puedes cambiar de idioma en **Audio → Pista de audio**. Para ver el vídeo en el navegador, descarga los dos archivos, abre `player.html`, elige **English** o **Русский** y selecciona `homeinventory.mp4`. Activa los subtítulos con **Captions** o **Субтитры**.

## Idioma de la interfaz

La aplicación se abre en inglés por defecto. Elige **English** o **Русский** en la parte superior de la página, incluso en la pantalla de inicio de sesión. El navegador guarda tu elección en una cookie durante un año. Guarda los cambios del formulario antes de cambiar de idioma. La página se vuelve a cargar con la misma dirección y los mismos parámetros de búsqueda. Los enlaces QR se mantienen.

Las direcciones del tipo `/en/<path>` y `/ru/<path>` son una propuesta para el futuro. Si se incorporan, los enlaces QR actuales deberán seguir funcionando sin prefijo de idioma.

## Qué puedes hacer

- Crear espacios independientes para el hogar, un taller o una comunidad con roles de propietario, editor y observador.
- Añadir objetos y fotos mediante formularios y organizarlos por lugares y contenedores.
- Buscar y filtrar objetos, imprimir etiquetas y escanear códigos QR para abrir fichas a las que tengas acceso.
- Trasladar contenedores y objetos y consultar el historial de movimientos.
- Registrar el préstamo de un objeto a un participante y su devolución.
- Publicar una ficha y retirarla después. Para abrir una etiqueta QR se requiere iniciar sesión y tener acceso al espacio.
- Descargar una lista en CSV y trasladar el catálogo con fotos en un ZIP.

La contabilidad, el control profesional de existencias y la tasación de seguros quedan fuera del alcance del proyecto. La IA, el uso completo sin conexión y las notificaciones automáticas siguen siendo propuestas.

## Acceso y traslado del catálogo

El observador puede consultar el catálogo y descargar un CSV con **todos los objetos del espacio activo**, incluso si se han aplicado filtros. El editor también puede modificar el catálogo y registrar préstamos y devoluciones. El propietario gestiona además los participantes, las publicaciones y la exportación en ZIP. Los superusuarios tienen acceso a todos los espacios.

La primera importación de un ZIP crea un espacio privado nuevo con el catálogo y las fotos. No se transfieren las cuentas, los roles, los préstamos, el historial de movimientos ni las fichas públicas. Imprime etiquetas nuevas para los objetos y contenedores importados. Mantén la confidencialidad de ambas exportaciones. Para restaurar la instalación completa, guarda una copia de seguridad conjunta de la base de datos y los archivos multimedia.

## Instalación local

El ejemplo usa Python 3.14. [requirements.txt](requirements.txt) fija las versiones de Django y de las demás dependencias. SQLite es la base de datos predeterminada. La lista común incluye `psycopg2`. Para compilarlo a partir del código fuente se necesitan un compilador de C, los archivos de cabecera de Python y PostgreSQL y la utilidad `pg_config`, incluso si usas SQLite.

```bash
git clone https://github.com/Artem7898/homeinventory.git
cd homeinventory
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install --require-hashes -r requirements.txt
cp .env.example .env
```

El archivo de ejemplo ya incluye `DEBUG=True` para el desarrollo local.

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py collectstatic --noinput
python manage.py runserver 127.0.0.1:8000
```

Abre [http://localhost:8000](http://localhost:8000), inicia sesión y crea un espacio. No hay registro público. Un administrador crea las cuentas y el propietario del espacio asigna los roles. Usa una cuenta normal para las tareas diarias.

El escáner integrado acepta enlaces del mismo origen que la página abierta. Usa el protocolo, el dominio y el puerto configurados en `PUBLIC_BASE_URL`. El servidor local del ejemplo solo está disponible en este equipo. Para usar la cámara de un teléfono, elige un despliegue HTTPS accesible desde ese dispositivo y configura su dirección antes de imprimir las etiquetas.

Si usas `uv`, sustituye los pasos de creación del entorno e instalación de dependencias por estos comandos. Después, activa el entorno y continúa con `cp .env.example .env`.

```bash
uv venv --python 3.14 .venv
uv pip sync --python .venv/bin/python --require-hashes requirements.txt
```

## Actualizar una instalación existente

Antes de aplicar las migraciones, guarda una copia de seguridad coherente de la base de datos **y** los archivos multimedia. Comprueba la restauración por separado. Conserva los datos originales hasta verificar la copia. Sigue el procedimiento de la [guía de despliegue](docs/DEPLOYMENT.md).

La migración traslada los objetos, las categorías y los lugares anteriores al espacio privado «Импортированные данные» («Datos importados»). Al principio solo pueden acceder los superusuarios. Revisa el contenido y asigna un propietario de forma explícita.

## Comprobaciones antes de enviar cambios

```bash
python manage.py test --settings=config.test_settings
python manage.py makemigrations --check --dry-run --settings=config.test_settings
```

Comprueba la configuración de producción por separado con las variables de entorno adecuadas y `DEBUG=False`.

```bash
python manage.py check --deploy --fail-level WARNING
```

Ejecuta las pruebas aunque `check` termine sin errores. Mantén visibles las advertencias. El flujo de integración continua y la [guía de contribución](CONTRIBUTING.md) describen las pruebas en el navegador y la revisión de dependencias. Además de la emulación, comprueba una cámara real y una etiqueta impresa.

## Despliegue seguro

En producción se necesitan una `SECRET_KEY` exclusiva, valores exactos de `ALLOWED_HOSTS` y `CSRF_TRUSTED_ORIGINS`, una dirección HTTPS canónica en `PUBLIC_BASE_URL` y almacenamiento privado persistente. Mantén fuera de Git el archivo `.env`, la base de datos, las fotos y las copias de seguridad. Configura el proxy inverso para que el acceso a `media/` siempre pase por la comprobación de permisos de la aplicación.

Ejecuta las migraciones en un paso separado del despliegue y programa copias de seguridad periódicas. Consulta la [guía de despliegue](docs/DEPLOYMENT.md) para conocer el procedimiento.

## Contribuciones y licencia

La [guía de contribución](CONTRIBUTING.md) explica los requisitos para los cambios y las pruebas. La documentación técnica está disponible en inglés y ruso. El propietario todavía no ha elegido una licencia para el proyecto. Ni la antigua insignia MIT ni el carácter público del repositorio otorgan una licencia MIT. Los componentes de terceros conservan sus propias licencias.
