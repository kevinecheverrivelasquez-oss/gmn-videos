# Plantilla 3D de Gol de Media Noche (rehecha el 17 dic 2026)

Estadio de noche, Luna (lechuza violeta) y Tinto (pocillo de peltre) en la mesa con gorrito navideño,
un jugador en bloques y la pantalla gigante. Para un video nuevo solo se escribe un `episodio.json`.

## Cómo se hace un video (sesión o rutina)

1. Una vez por máquina: `bash instalar.sh` (instala Blender 5.3.1 como módulo de Python, las voces Kokoro y ffmpeg; baja los modelos de voz a `modelos/` si faltan).
2. Copiar esta carpeta a un lugar de trabajo (por ejemplo `cp -r .../3d/plantilla ~/g3d/`), porque `modelos/` y los cuadros pesan.
3. Crear una carpeta con su `episodio.json` (copiar uno de `ejemplos/`).
4. `bash hacer_video.sh CARPETA` (rápida: 40 % y 6 muestras, unos 3,4 s por cuadro con 2 hilos) o `bash hacer_video.sh CARPETA normal`.
   Un video de 20 s sale en unos 17 minutos con 4 núcleos; uno de 48 s, en unos 45.
5. Intro: `bash final.sh CARPETA "TÍTULO" "ETIQUETA" SALIDA.mp4` le pone delante la intro violeta
   ("EL CAFÉ DE MEDIANOCHE", escudo, tinto y balón) y la bandera como transición. La intro arranca ya armada, sin negro.
   Para otra serie: 5.º argumento `"LÍNEA 1|LÍNEA 2"`.
6. Copia liviana para el celular: `ffmpeg -i SALIDA.mp4 -vf scale=720:-2 -c:v libx264 -crf 28 -preset slow -c:a aac -b:a 96k liviana.mp4` (queda por debajo de 8 MB).
7. Historia de intriga (12 s): `bash historia.sh CARPETA/frames INI_MISTERIO INI_REVELA INI_CIERRE "PISTA1" "PISTA2" "NOMBRE" SALIDA.mp4`.

## Qué va en episodio.json

- `jugador`: colores en hex de `camiseta`, `detalle` (pantaloneta y cuello), `medias`, `piel`, `pelo` y `numero`.
  Rasgos opcionales: `peinado` (rizos, corto, rapado o mono), `barba` (corta o poblada), `contextura` (1.0 a 1.12).
  En resultados, el jugador lleva los colores del equipo protagonista (sin escudo ni nombre de nadie real si no hace falta).
- `lineas`: cada línea es una frase de un narrador.
  - `quien`: `L` Luna (voz ef_dora) o `T` Tinto (voz em_alex juvenil: velocidad 1.05 y 1,5 semitonos más agudo, desde el 22 dic 2026). Luna a velocidad 1.0. Ambas con limpieza de voz y la música que baja cuando hablan. `texto`: lo que dice y el subtítulo. `dice`: otra pronunciación.
  - `pantalla`: el jugador frente a la pantalla gigante. `{"arriba","grande","abajo"}` o contador `{"arriba","contador","prefijo","sufijo","abajo"}`.
    Sirve para marcadores ("3 - 1"), tabla ("1. SFE 11 PTS"), fechas y cifras.
    Opcional `"colores": ["#izq", "#der"]`: barras con el color de cada equipo a los lados de la pantalla (18 dic).
    Opcional `"linea": ["2003", "2004", ...]` y `"activo": 1`: línea de tiempo de una carrera abajo en la pantalla, que se va llenando en dorado hasta el año de esa frase (20 dic, video de Dayro).
    Opcional `"racha": 7` (con un `contador`): fila de balones que se encienden uno por uno en dorado, con chispa, el número sube al mismo ritmo y el último late con un halo (22 dic, video de Camilo Durán).
    Opcional `"jugada": {"tipo": "pase", "nombres": ["QUIEN PASA", "QUIEN DEFINE"]}` o `{"tipo": "tiro_libre", "nombres": ["QUIEN PATEA"]}`: en vez del número grande, una pizarra con la cancha que se abre, la pelota dibujando su trayectoria en dorado y un "GOL" que rebota al final. Va con `"arriba"` y `"abajo"` (el texto de abajo sale cuando termina la jugada). (20 dic, video de Lucumí).
  - `camiseta`, `pantaloneta`, `medias`, `sin_numero`: cambian el uniforme desde esa línea.
  - `confeti`: true. `toma`: "ancha" (los dos narradores). `cierre`: true (toma final abierta con Tinto de brazos abiertos).
  - Un "!" en el texto hace que Tinto salte.
- Formato que pidió Kevin: noticia principal, un par de novedades más y una pregunta para los comentarios, 40 a 60 s.
  Mejorar un detalle gráfico en cada video y contar cuál.

## Dinamismo (17 dic 2026, Kevin: "más dinamismo, no tan plano")

Desde esta versión los videos ya no se quedan en una toma por frase:
- Cada frase se parte en subtomas de unos 1,6 s que cambian de ángulo: plano medio que se acerca, primer plano (lente 72),
  órbita desde un lado, contrapicado y un plano abierto de reacción con los dos narradores.
- En la pantalla gigante: plano bajo de frente, barrido lateral, plano desde el piso y, cuando el jugador celebra,
  un empuje de cámara hacia la pantalla con zoom de golpe y sacudón.
- Al entrar cada subtoma hay una transición (ver Transiciones); las frases con "!" sacuden más la cámara.
- Los números de la pantalla rebotan al aparecer, el contador da un golpe y un destello al llegar, y la línea de abajo sube.
- Los subtítulos entran con un golpe de tamaño.
- En `episodio.json` se puede ajustar: `"dinamismo"` (0 = tomas largas y quietas de antes, 1 normal, 1.5 más movido)
  y `"corte"` (cuadros por subtoma, 48 por defecto; 36 corta más rápido). No cambia el tiempo de render.
- Regla: ninguna toma quieta de más de 2 s salvo el alejamiento final del cierre.

## Transiciones (23 dic 2026, Kevin: "tienen muchos zoom en las transiciones")

Ya no todas las subtomas entran con zoom de golpe. Se mezclan tres tipos:
- **Corte seco** cuadrado al golpe de la música (124 BPM), sin zoom. Es el más común.
- **Barrido** (whip pan): la cámara llega girando rápido desde un lado en 6 cuadros, con desenfoque horizontal (post.sh) y un whoosh suave (mezcla.py).
- **Zoom de golpe** con sacudón, solo en lo fuerte: frases con "!", el número o la jugada que se revela en la pantalla gigante, goles con confeti.
- Patrón para lo que no es fuerte: corte, barrido, corte, corte, barrido, corte (se repite).
- `escena.py` deja `transiciones.json` con el cuadro y el tipo de cada transición.
- En `episodio.json`: `"transiciones": "zoom"` vuelve a como era antes (todas con zoom). Por defecto `"mezcla"`.

## Reglas de la cuenta

- Todo video de Gol de Media Noche sale en este estilo 3D con Luna y Tinto. Nada de PRINTMORE3D aquí.
- Nada de escudos oficiales, fotos de jugadores ni imágenes de partidos.
- El video arranca con imagen y sonido desde el primer cuadro: nunca negro ni fundido desde negro.
- Datos confirmados con dos medios antes del guion. Kevin revisa y da el visto bueno; nada se publica ni se programa sin él.

## Archivos

- `escena_base.py` (estadio, narradores, jugador) + `escena_ep.py` (tomas y gestos): se unen en `escena.py`.
- `voz.py`, `tiempos.py`, `pantallas.py`, `musica.py`, `mezcla.py`, `render.py`, `post.sh`: pasos de `hacer_video.sh`.
- `intro/intro.py` (intro nueva), `intro/trans.py` (bandera), `intro/whoosh.wav`, `intro/assets/`.
- `ejemplos/`: `bienvenida` (prueba de hoy), `resultados_campeon` (Santa Fe campeón, guion de resultados), `lucho` (perfil de un jugador).
- `modelos/`: no se guarda aquí; `instalar.sh` lo baja (115 MB).

## Copia en GitHub (22 dic 2026)

Esta carpeta es la misma plantilla de /mnt/project-files/gol-de-media-noche/3d/plantilla/, subida aquí para que las
rutinas (que corren en sesiones nuevas sin esa carpeta) la encuentren. Para usarla:

    git clone --depth 1 --filter=blob:none --sparse https://github.com/kevinecheverrivelasquez-oss/gmn-videos ~/gmn
    git -C ~/gmn sparse-checkout set plantilla-3d
    cp -r ~/gmn/plantilla-3d ~/g3d && bash ~/g3d/instalar.sh

Si se mejora la plantilla, actualizar las dos copias.
