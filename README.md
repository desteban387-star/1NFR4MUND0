# InfoBot - Plataforma de Bienestar Universitario

Proyecto web moderno diseñado para la Institución Universitaria de Envigado (IUE). InfoBot es una plataforma estudiantil para explorar programas de bienestar, eventos, notificaciones y soporte académico.

## Características

- Página responsive con diseño juvenil, académico y tecnológico.
- Secciones de programas, buscador inteligente, chatbot IA, panel administrativo, calendario, perfil de estudiante y notificaciones.
- Modo claro y oscuro.
- Backend en Python Flask con persistencia SQLite (fácil migración a MySQL mediante `DATABASE_URL`).
- Interfaz basada en tarjetas animadas y efectos suaves.

## Ejecutar el proyecto

1. Crear un entorno virtual:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

2. Instalar dependencias:

```powershell
pip install -r requirements.txt
```

3. Ejecutar la aplicación:

```powershell
python app.py
```

4. Abrir en el navegador:

```text
http://127.0.0.1:5000
```

## Migración a MySQL

Si deseas usar MySQL en lugar de SQLite, define la variable de entorno `DATABASE_URL` con la URI de conexión de SQLAlchemy:

```powershell
$env:DATABASE_URL = 'mysql+pymysql://usuario:contraseña@servidor/basededatos'
python app.py
```

## Notas

- El chatbot responde preguntas frecuentes con respuestas predeterminadas.
- El panel administrativo permite agregar programas desde la interfaz.
- Las preferencias de tema y favoritos se almacenan en `localStorage`.
