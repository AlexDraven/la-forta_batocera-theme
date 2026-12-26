# La Forta: tema para Batocera

Tema creado por Arcade Fighters para el arcade de La Fortaleza, el bar lúdico de Pichincha, Rosario.
Pensado para pantallas 16:9 y equipos modestos como la Raspberry Pi 3.

## Instalación

Copiar esta carpeta a `/userdata/themes/` y elegir el tema en los ajustes de interfaz de Batocera.

## Estructura

- `theme.xml`: diseño, colores y tipografías (los colores están en `<variables>`).
- `splash.xml`: pantalla de carga de la interfaz.
- `art/`: fondos de 1920x1080, generados.
- `fonts/`: Cinzel y Nunito Sans, con licencia SIL OFL.
- `splash/`: video e imagen de arranque, generados con `tools/build_splash.py` (requiere ffmpeg). El video va en `/userdata/splash/`.
- `tools/build_art.py`: regenera `art/` desde `tools/fuentes/`. Requiere Pillow.

Los logos y la mascota Fortalium pertenecen a sus dueños (La Fortaleza y Arcade Fighters).
