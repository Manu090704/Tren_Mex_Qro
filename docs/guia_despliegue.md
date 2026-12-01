# Guía para publicar los mapas después de recibir el repositorio

Esta guía explica cómo dejar publicados los mapas interactivos en GitHub Pages desde su cuenta, una vez que acepte la transferencia del repositorio `Tren_Mex_Qro`. Toma unos cinco minutos y solo se hace una vez.

Al terminar, los mapas quedarán en:

```text
https://<su-usuario>.github.io/Tren_Mex_Qro/
```

Por ejemplo, para la cuenta `FBenita` la dirección será `https://fbenita.github.io/Tren_Mex_Qro/`. La portada tiene enlaces a los cuatro mapas.

No hay que instalar nada, ni modificar código, ni crear contraseñas o tokens. La publicación la hace GitHub Actions con el archivo [`.github/workflows/pages.yml`](../.github/workflows/pages.yml), que ya está en el repositorio.

> Las capturas se tomaron en la cuenta `Manu090704`. En su cuenta verá su propio usuario en lugar de ese nombre; los botones y menús son los mismos.

## Paso 1. Aceptar la transferencia

1. GitHub le enviará un correo con el asunto de la transferencia de `Tren_Mex_Qro`. Abra el enlace y acepte.
2. Abra el repositorio. En la parte superior debe aparecer `<su-usuario> / Tren_Mex_Qro`.

![Página principal del repositorio con la pestaña Actions señalada](img/actions.png)

## Paso 2. Activar GitHub Pages con GitHub Actions

1. Entre a la pestaña **Settings** del repositorio (arriba a la derecha).
2. En la barra izquierda, dentro de la sección *Code, planning, and automation*, abra **Pages**.
3. En **Build and deployment → Source**, elija **GitHub Actions**. Se guarda solo.

No pulse **Configure** en las tarjetas *GitHub Pages Jekyll* ni *Static HTML* que aparecen debajo: esos botones crean otro workflow que chocaría con el que ya existe. Tampoco elija *Deploy from a branch*, porque con esa opción GitHub ignora el workflow.

## Paso 3. Confirmar que las acciones están permitidas

1. En **Settings**, abra **Actions → General** en la barra izquierda.
2. En **Actions permissions** debe estar seleccionado **Allow all actions and reusable workflows**. Normalmente ya lo está; si no, selecciónelo y pulse **Save**.

## Paso 4. Ejecutar la publicación por primera vez

La transferencia no dispara el workflow por sí sola, así que la primera vez hay que lanzarlo a mano.

1. Abra la pestaña **Actions** (la que está señalada en la captura del paso 1).
2. En la barra izquierda, haga clic en **Publicar mapas en GitHub Pages**.

   ![Pestaña Actions con el workflow Publicar mapas en GitHub Pages señalado](img/workflow.png)

3. A la derecha aparecerá el aviso *This workflow has a workflow_dispatch event trigger* con el botón **Run workflow**. Púlselo, deje la rama en `main` y confirme con el botón verde **Run workflow**.

Otra forma: abra la ejecución más reciente de la lista y pulse **Re-run all jobs** (arriba a la derecha en la siguiente captura).

## Paso 5. Revisar el resultado

La ejecución tarda menos de un minuto. Abra la ejecución en la pestaña **Actions**:

![Ejecución terminada con el botón Re-run all jobs y la dirección publicada señalados](img/rerun-all-jobs.png)

- **Palomita verde en `construir` y en `publicar`:** los mapas ya están publicados. La dirección aparece debajo de `publicar` (recuadro inferior de la captura) y también en **Settings → Pages**.
- **Cruz roja:** vea la sección de problemas comunes más abajo, corrija y pulse **Re-run all jobs**.

Los avisos amarillos *Node.js 20 is deprecated* que aparecen en *Annotations* no son errores: indican que GitHub actualizará la versión de Node.js de sus acciones oficiales. La publicación funciona igual.

## Después de la primera vez

No hay que repetir estos pasos. Cada vez que se haga push a `main` con cambios en la carpeta `maps/`, el workflow vuelve a publicar los mapas solo.

Los mapas no se recalculan en GitHub. Para actualizarlos hay que volver a ejecutar los notebooks, revisar los HTML que quedan en `maps/` y hacer commit y push de esa carpeta. El detalle está en la sección "Publicar los mapas en GitHub Pages" del [README](../README.md#publicar-los-mapas-en-github-pages).

## Problemas comunes

| Qué se ve | Causa probable | Solución |
|---|---|---|
| Falla el paso *Preparar GitHub Pages* | Pages no está activado o la fuente no es *GitHub Actions* | Repita el paso 2 y pulse **Re-run all jobs** |
| No aparece la pestaña **Actions** o el workflow no corre | Las acciones están desactivadas en el repositorio | Repita el paso 3 |
| La dirección da error 404 | La publicación no ha terminado o falló | Revise que `construir` y `publicar` tengan palomita verde y espere un minuto |
| En **Settings → Pages** no aparece la opción *GitHub Actions* | El repositorio es privado y la cuenta es gratuita | GitHub Pages en cuentas gratuitas requiere que el repositorio sea público (**Settings → General → Danger Zone → Change visibility**) |
| Los mapas publicados no muestran los cambios más recientes | El push no incluyó la carpeta `maps/` | Haga commit y push de los HTML de `maps/`, o ejecute el workflow a mano como en el paso 4 |

## Notas

- La dirección anterior, `https://manu090704.github.io/Tren_Mex_Qro/`, deja de funcionar después de la transferencia. Comparta la nueva.
- Si tiene una copia local del repositorio, apúntela a la nueva dirección (GitHub redirige la anterior, pero conviene actualizarla):

  ```bash
  git remote set-url origin https://github.com/<su-usuario>/Tren_Mex_Qro.git
  ```

- Si en el futuro el repositorio cambia otra vez de dueño, el nuevo dueño solo tiene que repetir los pasos 2 a 5.
