# Requisitos y verificación — Vivienda L1/L2/L4

| Parámetro | Valor | Fuente |
|---|---|---|
| Ejes X 1-2-3-4-5 | 0 / 326 / 496 / 786 / 1086 cm | L1 (326, 170) y L2 (496, 290, 300) |
| Ejes Y A-B-C-D-E-F-G | 0 / 306 / 426 / 640 / 725 / 809 / 959 cm | L1 / L2 |
| Espesor de muro | 11.2 cm | L2: OSB 11,1 + 90CA085 + OSB 11,1 |
| Altura de muros | 240 cm | L3 |
| Radier / fundación corrida | 10 cm / 50 x 40 cm | L1 |
| Alero | 55 cm | L4 |
| Cumbrera principal | y = 363 cm, altura 172 cm sobre el nivel de muros | L4 plano de techumbre y cerchas 1 y 3 |
| Pendientes | cuerpo principal 41 %, ala sur 61 % | Derivadas de las cerchas (L4 rotula 33 %: se priorizó la geometría de las cerchas) |
| Vanos (ancho x alto) | V1 121x130, V2 100x130, V3 60x50, V4 183x205 (desde piso); cabezal a 205 cm | L3 (el antepecho resulta 205 - alto) |
| Puertas (alto x ancho) | P1 205x85, P2 205x70 | L2 y L3 |

## Verificación

| Prueba | Resultado | Detalle |
|---|---|---|
| Huella exterior (ejes 1-5 x A-G) | OK | 1097.2 x 970.2 cm (cota L2: 1086 x 959 + espesor) |
| Ventanas V1=4, V2=1, V3=2, V4=1 | OK | {'V1': 4, 'V4': 1, 'V3': 2, 'V2': 1} |
| Puertas P1=1, P2=6 | OK | {'P2': 6, 'P1': 1} |
| Largo de cordón superior = cercha 1 (451) y cercha 3 (329) de L4 | OK | cercha 1: 452 cm, cercha 3: 329 cm |
| Valle de ala coincide con plano principal (vértice y base) | OK | verificado en y=600 |
| Luces de cerchas: 834 (cercha 1) y 560 (cercha 3) | OK | 832 y 560 cm |
| Cabezal de todos los vanos a 205 cm (L3) | OK | revisados 15 vanos |
| Superficie de radier | OK | 84.2 m2 (huella con muros, sin aleros) |

## Recintos (medidas libres entre caras de muro; nombres inferidos: los planos no los rotulan)

| Recinto | Ancho x largo (cm) | Área (m2) | Forma |
|---|---|---|---|
| Dormitorio 1 | 314 x 294 | 15.14 | en L: rectángulo principal (caja envolvente 314 x 628) |
| Baño 1 | 167 x 234 | 3.91 | rectangular |
| Sala-comedor y acceso | 448 x 798 | 39.93 | en L: rectángulo principal (caja envolvente 453 x 947) |
| Dormitorio 2 | 288 x 294 | 8.47 | rectangular |
| Pasillo | 85 x 108 | 0.92 | rectangular |
| Baño 2 | 196 x 108 | 2.12 | rectangular |
| Dormitorio 3 | 288 x 287 | 8.27 | rectangular |

## Capas

| Capa | Piezas | Volumen m3 |
|---|---|---|
| terreno | 1 | 210.0 |
| radier | 4 | 8.42 |
| muros_ext | 94 | 1.96 |
| revestimiento | 397 | 0.82 |
| muros_estructura | 416 | 2.1 |
| ventanas_marcos | 32 | 0.16 |
| ventanas_vidrio | 8 | 0.09 |
| puertas | 35 | 0.5 |
| cimientos | 19 | 11.37 |
| tabiques | 56 | 1.3 |
| encofrado | 147 | 1.6 |
| frontones | 4 | 2.1 |
| estructura_techo | 512 | 5.05 |
| cubierta | 146 | 1.97 |
| madera | 11 | 0.14 |
