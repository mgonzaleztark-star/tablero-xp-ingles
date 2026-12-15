# Tablero de XP · Inglés II · Cómo publicarlo (unos 10 minutos)

Funciona igual que la app del Reto de Bolsa: vive gratis en **Streamlit Community Cloud** y guarda los datos en una **hoja de Google** que tú puedes abrir y corregir.

## 1. La hoja de Google
1. Crea una hoja vacía en Google Drive llamada "Tablero XP Inglés II" y copia su ID (el texto entre `/d/` y `/edit` en el enlace).
2. **Reutiliza la cuenta de servicio del Reto de Bolsa**: comparte la hoja como **Editor** con el mismo correo que termina en `iam.gserviceaccount.com`. Así no tienes que crear nada en Google Cloud.

## 2. Publicar la app
1. Sube esta carpeta a un repositorio de GitHub (por ejemplo `tablero-xp-ingles`).
2. En https://share.streamlit.io: "Create app", elige el repositorio, la rama `main` y el archivo `app.py`.
3. En **Advanced settings > Secrets** pega lo mismo que en el Reto de Bolsa, cambiando solo `admin_password` (si quieres) y `sheet_key` por el ID de la hoja nueva.
4. Deploy. La app crea sola las pestañas `alumnos`, `xp` y `config` en la hoja.

## 3. Antes del Level 1 (15 de enero)
- Abre la app, escribe tu contraseña en la barra lateral (en el celular, la flecha `>>` de arriba a la izquierda) y entra al **modo docente**.
- Pestaña **Alumnos**: pega la lista, una línea por alumno: `Nombre Apellido, Clan, Clase` (clase: Ranger, Mage, Bard, Knight o Healer; también acepta arquero, mago, bardo, caballero, sanador). Si los clanes aún no tienen nombre, ponles 1 a 6 y luego los cambias en la tabla; la clase también se puede cambiar en la tabla.
- **Clases**: el bono se aplica solo al dar puntos (Ranger: Replay +20; Mage: Exit ticket +8; Bard: Participación +12; Knight: su primera penalización del parcial vale 0). El Healer tiene un panel en la pestaña Clase: elige al Healer y a un compañero de su clan y presiona "+10 XP" (una vez por parcial). Tu hoja de Google actual sirve: la columna `clase` se agrega sola.
- Pestaña **Ajustes**: parcial en curso = 1, meta = 120 XP.

## En clase
- **Clase > Uno por uno**: un toque por alumno (💬 +10 participación, ⚔️ +20 Boss battle, 🎟️ +5 exit ticket, 🎤 +15 Replay, 💔 −10).
- **A varios a la vez**: elige varios alumnos y una acción (útil para exit tickets). Si eliges un clan, aparece el botón "Todo el clan ganó el reto".
- ¿Te equivocaste? **Deshacer el último movimiento**.
- Proyecta la vista pública (la misma liga sin entrar como docente): se actualiza sola cada 20 segundos.
- Los alumnos abren la misma liga en su celular, sin cuenta: ven el ranking y en **Mi perfil** buscan su nombre para ver su nivel, sus logros y su historial.

## Al cerrar cada parcial
- **Cierre y ajustes > Cerrar el parcial**: revisa la lista de bonos de clan (equipo y campeón), presiona "Dar bonos y cerrar parcial" y el tablero pasa solo al siguiente parcial. Descarga las calificaciones DESPUÉS de cerrar, para que incluyan los bonos. El ranking "Todo el curso" sigue sumando todo.
- **Calificaciones**: (después de cerrar) elige el parcial y descarga el CSV con la participación sobre 20 (XP ÷ meta, con tope).

## Probar en tu computadora (opcional)
```
pip install -r requirements.txt
ADMIN_PASSWORD=profe streamlit run app.py
```
Sin secrets, guarda los datos en la carpeta `data/`.

Nota: la app se duerme si nadie la abre en varios días; ábrela 5 minutos antes de clase, como el Reto de Bolsa.

## Quest 0 · Diagnóstico
- Los alumnos lo contestan en la pestaña **🧪 Quest 0** del tablero, o directo con la liga `TU-LIGA/?quest=diagnostic` (la del código QR).
- En modo docente, pestaña **🧪 Diagnóstico**: QR para descargar, resultados por alumno (puntaje, nivel Rookie/Explorer/Warrior, aciertos por sección), promedio del grupo y las preguntas que más fallaron. Las respuestas se guardan en la hoja `diagnostico` de tu Google Sheet (se crea sola).
- Si después de actualizar ves un error, en Streamlit: Manage app → ⋮ → Reboot app.

## 🎧 Listening Missions (tarea semanal, 15%)

**Modo docente → pestaña 🎧 Missions**

1. La primera vez, clic en **Cargar las 8 misiones de la guía**. Quedan cerradas; la Mission 1 ya trae preguntas que sirven para cualquier canción con verbos en pasado.
2. Elige la misión, pega la **liga de YouTube** (se ve dentro del tablero; otra liga, como Drive, aparece como botón), revisa las preguntas y marca **Abierta**. Guarda.
3. Formato de preguntas:
   ```
   ? Pregunta abierta (la revisas tú)
   * Pregunta de opción múltiple (se califica sola)
   + opción correcta
   - opción incorrecta
   ```
4. Comparte la **liga directa o el QR** que aparece abajo (`?quest=mission&m=1`). También pueden entrar por la pestaña 🎧 Missions de la vista pública.
5. El alumno elige su nombre, ve el video y contesta. Solo puede entregar una vez.
6. En **Revisar entregas** ves lo que contestó cada uno. En `abiertas_ok` pon cuántas abiertas están bien y marca `revisada` (o usa **Marcar todas las abiertas como bien**). Guarda.
7. **Calificación de listening (15%)**: cada misión sobre 10, sin entrega = 0; cuentan solo las misiones abiertas o que ya tienen entregas. Descarga el CSV al cerrar el parcial.

Las missions no dan XP (tienen su propio 15%). Las hojas `misiones` y `entregas` se crean solas en el Google Sheet. Tras el push, si aparece un error, **Reboot app**.
