# Store listing (es-ES)

## Name

Underpressured

## Subtitle

Comprime y escala imágenes

## Promotional text

Comprime y redimensiona una carpeta entera de imágenes a la vez. Elige un preajuste y revisa cada archivo: su vista previa y cuánto ha bajado de peso. Todo en tu Mac.

## Description

Underpressured es una app gratuita y de código abierto para Mac que comprime, convierte y redimensiona imágenes. Suelta una carpeta entera o una sola imagen, elige tu configuración y la app se encarga de todas a la vez. Puedes guardar tu configuración como preajuste para la próxima vez y elegir dónde van los resultados. Al terminar, puedes comparar el tamaño de los archivos antes y después.

Todo se ejecuta en tu Mac. No se sube nada, no hay que crear ninguna cuenta y la app no recopila analíticas.

PREAJUSTES QUE RECUERDAN TU CONFIGURACIÓN
• Guarda en JPEG o PNG, o conserva el formato original
• Ajusta la calidad entre 0 y 100, o elige sin pérdida
• Limita el ancho, el alto o el lado mayor. La proporción se mantiene y nunca se agranda nada
• Conserva metadatos como EXIF, GPS, IPTC y XMP, o elimínalos
• Incluye cuatro preajustes: Equilibrado (convierte a JPEG), Web, Pequeño y Capturas de pantalla (convierte a PNG). Edítalos, duplícalos, reordénalos y guarda hasta 20
• Cambia de preajuste con Comando-1 a Comando-9. ¿Has cambiado uno por error? Puedes deshacerlo

DÓNDE VAN LOS ARCHIVOS REDUCIDOS
• Reemplaza los originales. Si quieres una red de seguridad, Underpressured puede enviar cada original a la Papelera en lugar de sobrescribirlo
• O exporta copias a la carpeta que elijas. Las carpetas que sueltas conservan sus subcarpetas
• Underpressured nunca sobrescribe un archivo existente. En su lugar añade un sufijo, como foto-2.jpg
• Los archivos guardados conservan las fechas, las etiquetas de Finder y los permisos del original
• Cada resultado se escribe primero en un archivo temporal, y Underpressured comprueba que el original no ha cambiado antes de guardar

FORMATOS
Abre JPEG, PNG, HEIC, WebP, TIFF, AVIF y JPEG XL. Guarda en JPEG y PNG. No admite GIF, RAW, imágenes animadas ni TIFF de varias páginas.

BAJO EL CAPÓ
• jpegli escribe JPEG progresivos. En modo sin pérdida, los JPEG se reescriben sin volver a codificar sus píxeles
• La reducción de paleta hace más pequeños los PNG con pérdida, sin bajar de un mínimo de calidad
• oxipng comprime los PNG sin pérdida sin cambiar ni un solo píxel
• El redimensionado usa un filtro Lanczos en luz lineal
• Los perfiles de color se conservan. Las imágenes CMYK se convierten a sRGB al recodificar

SABE CUÁNDO PARAR
• Si comprimir agrandaría un archivo, se conserva el original y la imagen se marca como «Ya es óptima»
• Se omiten las imágenes ya optimizadas con la misma configuración
• Los archivos ocultos, los paquetes y todo lo que no sea una imagen se dejan tal cual

HECHA PARA MAC
• Suelta archivos o carpetas en la ventana o en el icono del Dock, usa Archivo > Abrir o elige «Abrir con» en Finder
• Cada archivo optimizado muestra una pequeña vista previa en la lista. Los archivos en espera, omitidos o fallidos muestran un icono de estado, y si mueves o eliminas un archivo resultante, la lista indica que ya no está disponible. Puedes desactivar las vistas previas en Ajustes
• Mira los resultados con Vista Rápida, ábrelos o muéstralos en Finder
• Filtra los resultados: optimizadas, omitidas, fallidas o canceladas
• ¿Has cambiado de idea? Cancelar detiene toda la cola, incluso mientras se analiza una carpeta, y Underpressured borra los archivos a medio escribir
• Tu Mac no entra en reposo mientras se procesa la cola
• Cuando termina un lote, te avisa una notificación. Por defecto solo aparece si Underpressured está en segundo plano, y puedes cambiarlo
• El icono del Dock también puede rebotar una vez cuando un lote termina en segundo plano
• Habla inglés, español, portugués de Brasil, alemán, francés, árabe, japonés y chino simplificado

Underpressured es gratuita y de código abierto con licencia MIT.

## Keywords

jpeg,png,heic,webp,avif,jxl,optimizar,reducir,tamaño,lote,convertir,foto,web,captura,sin pérdida

## What's New

La lista de archivos ahora muestra una pequeña vista previa de cada imagen optimizada. Los archivos en espera, en proceso, omitidos o fallidos muestran un icono de estado, y si mueves o eliminas un archivo resultante, su fila indica que ya no está disponible. Para desactivar las vistas previas, ve a Ajustes > General > Lista de archivos.

Dos opciones nuevas de notificación en Ajustes > General:
• Hacer rebotar una vez el icono del Dock cuando el procesamiento termina en segundo plano
• Recibir la notificación aunque Underpressured esté en primer plano

Correcciones:
• Cancelar ahora detiene en el acto el análisis de una carpeta, sin leerla entera primero
• Un error en el optimizador de PNG ya no cierra la app. En ese caso, la imagen se guarda con el codificador PNG estándar de macOS
• Los PNG con pérdida ya no gastan varias veces la memoria prevista. Ahora Underpressured procesa menos PNG grandes a la vez
