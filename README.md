# CONSOLAME

![CONSOLAME](docs/img/collage.png)

**Un juego navideño hecho por fans para SEGA Mega Drive / Genesis.**
*A fan-made Christmas game for the SEGA Mega Drive / Genesis.*

Es Navidad y una consola está sola, triste, sin que nadie la prenda. Suena el teléfono: las otras dos la invitan a un asado. Pero los robots quieren destruir el formato físico y hay que abrirse paso hasta la parrilla.

> 🎄 **Proyecto sin fines de lucro.** CONSOLAME es un fan game hecho con cariño y con buenos deseos para las fiestas. No se vende, no se cobra y no tiene publicidad. Ver [Aviso legal](#aviso-legal--legal-notice).

---

## Descargar y jugar

La ROM está en **[`rom/consolame.bin`](rom/consolame.bin)** y en la sección **[Releases](../../releases)**.

- **Consola real:** funciona en una **SEGA Mega Drive / Genesis** (NTSC o PAL) con un cartucho flash o everdrive. Ocupa **4 MB (32 Mbit)**; el juego usa unos 2,1 MB.
- **Emuladores:** Genesis Plus GX, BlastEm, Kega Fusion, RetroArch, etc.
- **Mando:** de 3 botones alcanza.

## Cómo se juega

| Botón | Acción |
|---|---|
| Flechas | Moverse |
| A / C | Saltar |
| B | Ataque (distinto para cada consola) |
| START | Pausa |

Al empezar elegís **Español o English**: cambian todos los textos del juego.

### Los personajes

| Consola | Nivel | Habilidad | Jefe |
|---|---|---|---|
| **Nintendo** | Rambla Turbo: velocidad, rulos, una bajada y una subida gigantes | **B**: giro corto. **Abajo + B**: carga en el lugar y al soltar sale disparado | **Switchtron**, una consola voladora que tira keycards |
| **SEGA** | Barrio de Ladrillo: plataformas y bloques | **B**: martillazo con cartucho. El **chip 32** le suma el 32X (lo pierde si lo golpean) | **El Coloso**, un gigante hecho del cartel de Hollywood. Solo se lo lastima cuando apoya los puños: pegale a los puños o subite y dale en la cabeza |
| **PlayStation** | Castillo 3D, con un zorrito camarógrafo que lo sigue | **B**: sable de CD. **Triple salto**: tres saltos seguidos, el último con voltereta | **Cincotron**, que rompe CDs y te tira los pedazos |

Al llegar a la meta, las otras dos consolas te esperan en el asado: **¡LLEGASTE!** y después **¡FELICES FIESTAS!**

## Capturas

| | | |
|---|---|---|
| ![](docs/img/01_nikita.png) | ![](docs/img/02_titulo.png) | ![](docs/img/03_menu.png) |
| ![](docs/img/04_historia.png) | ![](docs/img/05_llamada.png) | ![](docs/img/06_sega_barrio.png) |
| ![](docs/img/07_sega_chip32.png) | ![](docs/img/08_coloso_punos.png) | ![](docs/img/09_coloso_golpe.png) |
| ![](docs/img/10_coloso_rayo.png) | ![](docs/img/11_nintendo_rambla.png) | ![](docs/img/12_nintendo_rulo.png) |
| ![](docs/img/13_nintendo_subida.png) | ![](docs/img/14_switchtron.png) | ![](docs/img/15_playstation_castillo.png) |
| ![](docs/img/16_playstation_triple_salto.png) | ![](docs/img/17_cincotron.png) | ![](docs/img/18_llegaste.png) |
| ![](docs/img/19_felices_fiestas.png) | | |

## Compilar desde el código

Necesitás Linux (o WSL) con:

- `gcc-m68k-linux-gnu` (compilador para el Motorola 68000)
- Python 3 con `numpy`, `opencv-python`, `Pillow` y `scipy`

```sh
make data   # convierte gráficos, niveles y música (carpetas art/ y tools/)
make        # genera consolame.bin
```

### Estructura

- `src/` — el juego en C y ensamblador 68000: arranque, video, sonido (YM2612 + PSG), niveles, jefes, menús e historia.
- `tools/` — scripts en Python que convierten los dibujos a formato Mega Drive y generan los niveles y la música.
- `art/` — sprites y pantallas originales.
- `docs/img/` — capturas.

La música son villancicos tradicionales de dominio público arreglados para el chip de sonido de la Mega Drive.

---

## Aviso legal / Legal notice

**Español.** CONSOLAME es un proyecto **hecho por fans, sin ningún fin de lucro**. No se vende ni se cobra de ninguna forma. Las consolas, marcas, logos, personajes y objetos que aparecen o se mencionan (SEGA, Mega Drive, Genesis, 32X, Nintendo, Super Nintendo, Switch, PlayStation, Hollywood y otros) **pertenecen a sus respectivos dueños**, y este proyecto no está asociado, patrocinado ni aprobado por ellos. Es un homenaje hecho con buenos deseos para las fiestas. Si sos titular de algún derecho y querés que algo se modifique o se quite, abrí un issue y se atiende enseguida.

**English.** CONSOLAME is a **non-profit, fan-made project**. It is not sold or monetized in any way. All consoles, trademarks, logos, characters and objects shown or mentioned (SEGA, Mega Drive, Genesis, 32X, Nintendo, Super Nintendo, Switch, PlayStation, Hollywood and others) **belong to their respective owners**. This project is not affiliated with, sponsored or endorsed by them. It is a tribute made with good wishes for the holidays. If you are a rights holder and want something changed or removed, please open an issue.

---

Hecho por **tipitochen** · YouTube: [@tipitochen](https://www.youtube.com/@tipitochen)

🎄 *¡Que nunca falten los amigos, ni un cartucho para soplar! ¡Felices fiestas!* 🎄
