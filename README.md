# MailFlow — Email workflow automation

Offline draft-planning lab for branch migration communications. The original PyQt5/Outlook desktop application is retained below as a legacy workflow; it requires a private configuration and classic Outlook. It is not exercised against actual mailboxes in CI.

## Safe preview (Python 3.12, no dependencies)

```sh
python -m unittest discover -s tests -v
python -m mailflow.planner --branch 0001 --branch 0002 --task Dia-Migracion --date 2026-12-15 --patch KB1 --patch KB2
```

The independent planner validates branch codes, ISO dates and patch identifiers, supports grouped, individual and migration-day draft plans, and renders escaped HTML. All preview recipients use example.invalid. The preview does not import Outlook, create mailbox items or send messages. Its built-in templates are demonstration content, not reproductions of private OFT files. See [roadmap](docs/roadmap.md).

## Templates and replay protection

The versioned demo catalog lives in `mailflow/demo_templates.json`. An optional trusted local catalog can be selected with `--catalog`. Unknown tokens, duplicate keys and malformed fields are rejected. Dynamic HTML values are escaped; catalog HTML itself is trusted content, not sanitized untrusted markup.

```sh
mkdir -p artifacts
python -m mailflow.planner --branch 0001 --task tarea-notificacion --date 2026-12-15 --history artifacts/history.db
```

The optional SQLite ledger identifies each logical draft by task, selected branches, migration date and patch. Exact replays are unchanged; modified content under an existing identity is a conflict, never silently overwritten. SQLite serializes writes. This protects the offline ledger only, not the historical Outlook application's mailbox. Omitting --history leaves preview generation read-only.

## Desktop preview studio

```sh
python -m pip install -r requirements-preview.txt
python -m mailflow.desktop
```

The desktop studio supports workflow selection, date and patch input, searchable branch selection, individual draft previews, recipient inspection and explicitly confirmed local persistence. Editing any planning input invalidates the previous preview. All recipients remain synthetic; no Outlook installation or credentials are necessary. The local ledger is stored under the user's home directory at .mailflow/history.db. The interface uses the bundled demo catalog, not private OFT templates, and blocks external preview resources and links. CI exercises actual GUI interactions in offscreen mode and captures a screenshot.

## Windows executable

Build the offline studio on Windows using Python 3.12:

```powershell
python -m pip install -r requirements-build.txt
python -m PyInstaller --noconfirm --clean --onefile --windowed --name MailFlow --icon correo.ico --add-data "sucursales.csv:." --add-data "mailflow/demo_templates.json:mailflow" preview_app.py
```

CI builds MailFlow.exe and verifies its bundled resources and preview workflow using --self-test. The executable is an unsigned offline demo; it does not include or connect to Outlook.

## Optional classic Outlook draft adapter

The adapter is a separate opt-in CLI, not part of the offline executable. It requires Windows, classic desktop Outlook, a configured default mailbox and the optional pywin32 dependency. It only accepts synthetic branch recipients in example.invalid.

```powershell
python -m pip install -r requirements-outlook.txt
python -m mailflow.planner --branch 0001 --task tarea-conforme --date 2026-12-15 | Set-Content -Encoding utf8 preview.json
python -m mailflow.outlook preview.json --confirm-create-drafts
```

The second command produces a local preview; the final command explicitly creates real draft items in the default Outlook Drafts folder. No mail is sent. Use a dedicated test profile: drafts may synchronize to its mailbox. Logical identities and content digests are stored in custom properties to detect sequential replays and conflicts among drafts still present in that folder. This is not a transactional mailbox ledger: concurrent executions, moved/deleted drafts and manual edits are not covered. On an uncertain save failure, the adapter stops; inspect the folder before retrying. Automated tests use a fake Outlook object model only, not an actual mailbox.

## Reproducible scale demonstration

```sh
python -m mailflow.scale --branches 500
```

The benchmark creates a migration-day preview with two patch IDs for each of 500 synthetic branches, records 5,000 unique draft identities in temporary SQLite storage, replays them in reverse input order, and checks a deliberate content conflict. The expected outcome is 5,000 new identities, zero additional records on replay, and one conflict without overwriting the original. CI publishes the measured timing and counts as JSON. The benchmark does not measure Outlook throughput or actual email delivery.

## Architecture

```mermaid
flowchart LR
    CLI[CLI] --> Planner
    GUI[PyQt desktop] --> Session
    Session --> Planner
    Planner --> Catalog[Versioned template catalog]
    Planner --> Preview[Offline draft plan]
    Preview --> Ledger[(SQLite preview ledger)]
    Preview --> Adapter[Separate opt-in Outlook adapter]
    Adapter --> Drafts[Classic Outlook Drafts]
```

The preview executable is intentionally independent of the optional Outlook adapter. No code in the new workflow sends email. Real mailbox access requires explicit CLI confirmation and remains unverified against a live profile.

## Historical desktop application

# Generador de Correos de Migración

Este proyecto es una aplicación de escritorio desarrollada en Python que automatiza la generación de correos electrónicos para el proceso de migración de sucursales. La aplicación utiliza PyQt5 para la interfaz gráfica y se integra con Microsoft Outlook para el envío de correos.

## Características

- 🖥️ Interfaz gráfica intuitiva
- 📧 Integración con Microsoft Outlook
- 📁 Gestión de plantillas de correo
- 🏦 Manejo de múltiples sucursales
- 📅 Programación de tareas de migración
- 🔄 Generación automática de correos basados en plantillas

## Herramientas de Desarrollo

Este proyecto fue desarrollado utilizando las siguientes herramientas:

- **Python 3.7+** - Lenguaje de programación principal
- **PyQt5** - Framework para la interfaz gráfica
- **Microsoft Outlook** - Cliente de correo electrónico
- **Cursor** - IDE con capacidades de IA para desarrollo asistido
- **Git** - Control de versiones
- **PyInstaller** - Empaquetado de la aplicación

### 🤖 Desarrollo con IA

Este proyecto fue desarrollado en parte con la asistencia de **Cursor**, un IDE moderno que utiliza inteligencia artificial para mejorar la productividad del desarrollo. Cursor ayudó en:

- Generación de código y documentación
- Refactoring y optimización
- Debugging y resolución de problemas
- Mejora de la estructura del proyecto
- Traducción y estandarización de comentarios

## Requisitos Previos

- Python 3.7 o superior
- Microsoft Outlook instalado
- Windows 10 o superior

## Instalación

1. Clonar el repositorio:
```bash
git clone https://github.com/TU_USUARIO/correo-proyecto.git
cd correo-proyecto
```

2. Crear un entorno virtual:
```bash
python -m venv .venv
```

3. Activar el entorno virtual:
```bash
# En Windows
.\.venv\Scripts\activate
```

4. Instalar las dependencias:
```bash
pip install -r requirements.txt
```

## Configuración

1. Asegúrate de tener el archivo `sucursales.csv` en el directorio raíz del proyecto
2. Verifica que el archivo `config.json` contenga la configuración correcta para:
   - Sufijos de correo electrónico
   - Tareas de migración
   - Configuración de la interfaz

### 📋 Configuración de Sucursales

El archivo `sucursales.csv` incluido en el proyecto contiene **datos de ejemplo** con 20 sucursales ficticias para demostración. Para usar el proyecto en producción:

1. **Reemplaza el contenido** del archivo `sucursales.csv` con tus datos reales
2. **Mantén el formato**: `Sucursal,Codigo` en la primera línea
3. **Estructura esperada**:
   ```csv
   Sucursal,Codigo
   NOMBRE SUCURSAL, 1234
   OTRA SUCURSAL, 5678
   ```

#### 📝 Datos de Ejemplo Incluidos

Los datos actuales son ficticios y incluyen sucursales como:
- CENTRO PRINCIPAL (0001)
- PLAZA MAYOR (0002)
- BARRIO NORTE (0003)
- etc.

**⚠️ Importante**: Estos datos son solo para demostración. Reemplázalos con información real de tu organización antes de usar en producción.

## Uso

1. Ejecuta la aplicación:
```bash
python main.py
```

2. En la interfaz:
   - Selecciona la cuenta de correo a utilizar
   - Elige el tipo de tarea
   - Ingresa el número de semana
   - Busca y selecciona las sucursales
   - Configura la fecha y otros parámetros necesarios
   - Selecciona la carpeta de plantillas
   - Haz clic en "Generar Correo"

## Estructura del Proyecto

```
correo-proyecto/
├── main.py              # Punto de entrada de la aplicación
├── ui_manager.py        # Gestión de la interfaz de usuario
├── email_manager.py     # Lógica de generación de correos
├── config.json          # Configuración general
├── requirements.txt     # Dependencias del proyecto
└── sucursales.csv      # Base de datos de sucursales
```

## Contribuir

1. Haz un Fork del proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## Licencia

Este proyecto está bajo la Licencia MIT - ver el archivo [LICENSE](LICENSE) para más detalles.

## Soporte

Si tienes alguna pregunta o problema, por favor abre un issue en el repositorio. 