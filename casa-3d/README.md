# Vivienda unifamiliar Metalcon — modelo 3D

Modelo generado a partir de las láminas estructurales L1 (fundación), L2 (muros), L3 (elevaciones) y L4 (techumbre).

| Archivo | Uso |
|---|---|
| `casa_3d.html` | Visor interactivo de un solo archivo (sin red): capas, vistas, corte horizontal |
| `casa.glb`, `casa.obj` + `material.mtl` | Modelo en metros, Y arriba, una malla por capa, con los colores de la paleta (Blender, SketchUp, Rhino, Revit…). Mantén `material.mtl` junto al `.obj` |
| `REQUISITOS.md` | Dimensiones con su fuente (lámina), supuestos y resultado de las verificaciones |
| `build_casa.py` | Generador paramétrico (`python3 build_casa.py`; requiere `trimesh`, `numpy`, `scipy`) |
| `viewer/` | Fuente del visor (`main.js`) y `build_viewer.py` (requiere `three` y `esbuild` vía npm) |
| `vista_*.png` | Capturas |

## Capas
Terreno · Fundación y radier · Muros exteriores (OSB) · Tabiques (OSB) · Estructura de muros (montantes 90CA085, soleras 92C085, dinteles, PL 100x0.85, cruces de San Andrés) · Revestimiento exterior (tablas de 15 cm) · Frontones · Marcos · Vidrios · Puertas · Estructura de techo (cerchas Howe, costaneras, cabios, limahoyas) · Cubierta (tejas asfálticas por hileras, negro grafito, cumbreras) · Madera (tapacanes y aleros).

## Decisiones que conviene revisar
- Las pendientes salen de las cerchas de L4 (cordones de 451 y 329 cm → cumbrera a 172 cm): 41 % en el cuerpo principal y 61 % en el ala sur. L4 rotula 33 %.
- L1 suma 1.076 cm entre ejes 1 y 5 y L2 suma 1.086; se usó L2.
- Revestimiento (tablas), tejas, madera de marcos y tapacanes y la paleta de colores vienen de la foto de referencia, no de los planos.
- El techo de L4 cubre zonas sin muros en L2 (suroeste y sureste); se modeló tal como está dibujado.
- La pendiente del portal de acceso no tiene dato: se usó la del cuerpo principal.
- Posiciones de vanos leídas de la planta a escala (error de pocos cm); tamaños y cabezales (205 cm) según L3.
