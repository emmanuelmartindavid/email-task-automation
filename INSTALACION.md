# Guía de Instalación - Generador de Correos de Migración

## Requisitos Previos

1. Microsoft Outlook debe estar instalado y configurado en la computadora
2. Windows 10 o superior

## Pasos de Instalación

1. Copiar la carpeta "GeneradorCorreos" que contiene los siguientes archivos:
   - `GeneradorCorreos.exe` (El programa principal)
   - `config.json` (Archivo de configuración)
   - `sucursales.csv` (Lista de sucursales)
   - `correo.ico` (Ícono de la aplicación)

2. Puede copiar la carpeta en cualquier ubicación de su preferencia, por ejemplo:
   - Escritorio
   - Documentos
   - C:\Programas\GeneradorCorreos

## Primer Uso

1. Abrir Microsoft Outlook y asegurarse de que:
   - La cuenta está correctamente configurada
   - Puede enviar y recibir correos
   - Tiene acceso a la carpeta "Borradores"

2. Ejecutar el programa:
   - Hacer doble clic en `GeneradorCorreos.exe`
   - La primera vez que lo ejecute, Windows puede mostrar una advertencia de seguridad
   - Hacer clic en "Más información" y luego en "Ejecutar de todos modos"

3. En la interfaz del programa:
   - Seleccionar la cuenta de Outlook a utilizar
   - Elegir el tipo de tarea
   - Ingresar el número de semana (opcional)
   - Seleccionar la(s) sucursal(es)
   - Ingresar la fecha de migración
   - Seleccionar la carpeta de plantillas

## Estructura de Carpetas Recomendada

```
C:\Programas\GeneradorCorreos\
│
├── GeneradorCorreos.exe
├── config.json
├── sucursales.csv
├── correo.ico
│
└── Plantillas\
    ├── Notificacion\
    │   └── plantilla.msg
    ├── Tarea2\
    │   └── plantilla.msg
    ├── Tarea4\
    │   └── plantilla.msg
    ├── Tarea9\
    │   └── plantilla.msg
    ├── Conforme\
    │   └── plantilla.msg
    └── Dia-Migracion\
        ├── tarea13.msg
        ├── tarea14.msg
        ├── tarea15.msg
        ├── tarea17.msg
        ├── tarea18.msg
        ├── tarea19.msg
        ├── tarea26.msg
        ├── tarea27.msg
        └── tarea28.msg
```

## Solución de Problemas

1. Si el programa no abre:
   - Verificar que todos los archivos estén en la misma carpeta
   - Asegurarse de que Outlook esté instalado y funcionando
   - Ejecutar como administrador

2. Si no se pueden generar correos:
   - Verificar que Outlook esté abierto
   - Comprobar que la cuenta seleccionada sea la correcta
   - Verificar que las plantillas estén en la ubicación correcta

3. Si las plantillas no se cargan:
   - Verificar que la estructura de carpetas sea la correcta
   - Comprobar que los archivos .msg estén en el formato correcto
   - Asegurarse de que los nombres de las plantillas sean correctos

## Notas Importantes

- El programa creará automáticamente carpetas en Outlook para organizar los correos por semana y sucursal
- Las plantillas deben ser archivos .msg de Outlook
- Se recomienda mantener una copia de seguridad de las plantillas
- El programa no modificará ni eliminará ningún archivo original
