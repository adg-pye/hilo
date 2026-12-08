# Hilo

Revista semanal **Hilo** y **Madeja**, la agenda cultural de Madrid. Web estática publicada con GitHub Pages e instalable en el móvil («Añadir a pantalla de inicio»), con lectura sin conexión.

## Cómo está hecha

- `index.html`: el Quiosco. Lee la lista de números de `numeros.json`.
- `hilo-<n>.html` y `madeja-<AAAA-MM>.html`: cada número, una página autónoma.
- `manifest.webmanifest`, `icons/` y `sw.js`: lo necesario para instalarla como app y leer sin conexión.
- `tools/publicar.py`: prepara un número nuevo (enlaces, iconos, modo sin conexión) y lo registra en `numeros.json`.

## Publicar un número

```bash
python3 tools/publicar.py hilo nuevo.html --num 7 --fecha 2026-12-14 --resumen "Autores y temas del número"
python3 tools/publicar.py madeja nueva.html --mes 202702 --titulo "Madeja Febrero 2027" \
  --periodo "Del 1 al 28 de febrero" --fecha 2027-01-25 --actualizada 2027-01-25 --resumen "..."
git add -A && git commit -m "Hilo Nº 7" && git push
```

GitHub Pages actualiza la web en un par de minutos.
