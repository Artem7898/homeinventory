# HomeInventory

HomeInventory ayuda a familias, talleres y pequeños grupos a saber qué objetos tienen, dónde están y quién los tiene prestados.

El catálogo se organiza en espacios privados con participantes, lugares, contenedores y objetos. El propietario puede compartir una ficha pública mediante un enlace y retirarla en cualquier momento. Solo se muestran el título y la descripción que el propietario introduce para esa ficha. Las etiquetas QR siguen requiriendo iniciar sesión y tener acceso al espacio.

Incluye formularios, fotografías, búsqueda, etiquetas QR, historial de movimientos, préstamos e importación y exportación de catálogos. No es un sistema contable ni de tasación de seguros. La IA, la sincronización completa sin conexión y las notificaciones automáticas siguen como propuestas condicionadas a necesidades comprobadas.

## Videotutorial · Tu primer catálogo

[Descargar el vídeo en MP4](docs/tutorial/homeinventory.mp4?raw=true) · [Capítulos y transcripciones](docs/tutorial/README.md) · [Descargar el reproductor](docs/tutorial/player.html?raw=true)

El vídeo dura 6 minutos y 38 segundos. Muestra la interfaz en ruso y ofrece audio y subtítulos en inglés y ruso. Para cambiar de idioma, descarga ambos archivos, abre `player.html`, selecciona `homeinventory.mp4` y elige **English** o **Русский**.

## Acceso y traslado del catálogo

El observador puede consultar el catálogo y descargar un CSV con **todos los objetos del espacio activo**, incluso si se han aplicado filtros. El editor también puede modificar el catálogo y registrar préstamos y devoluciones. El propietario gestiona además los participantes, las publicaciones y la exportación en ZIP. Los superusuarios tienen acceso a todos los espacios.

La primera importación de un ZIP crea un espacio privado nuevo con el catálogo y las fotos. No se transfieren las cuentas, los roles, los préstamos, el historial de movimientos ni las fichas públicas. Imprime etiquetas nuevas para los objetos y contenedores importados. Mantén la confidencialidad de ambas exportaciones. Para restaurar la instalación completa, guarda una copia de seguridad conjunta de la base de datos y los archivos multimedia.

## Desarrollo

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

```bash
python manage.py test --settings=config.test_settings
python manage.py makemigrations --check --dry-run --settings=config.test_settings
```

Antes de actualizar, guarda y comprueba una copia de la base de datos y de los archivos. Los datos anteriores se trasladan a un espacio privado accesible inicialmente solo para superusuarios. En producción se necesitan una clave secreta segura, dominios exactos, HTTPS y almacenamiento persistente privado. No publiques `media/` evitando la autorización de la aplicación.

Consulta la [guía de despliegue](docs/DEPLOYMENT.md), la [respuesta a la auditoría](docs/AUDIT-RESPONSE.md), el [plan](docs/ROADMAP.md) y la [guía de contribución](CONTRIBUTING.md). La documentación operativa detallada está actualmente en ruso.

El propietario todavía no ha elegido una licencia para el proyecto. La antigua insignia MIT no otorgaba una licencia MIT. Los componentes de terceros conservan sus propias licencias.
