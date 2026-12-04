# Store listing (fr-FR)

## Name

Underpressured

## Subtitle

Compressez et redimensionnez

## Promotional text

Compressez et redimensionnez un dossier d’images d’un coup. Choisissez un préréglage, puis voyez chaque aperçu et combien le fichier a maigri. Tout reste sur votre Mac.

## Description

Underpressured est une app Mac gratuite et open source qui compresse, convertit et redimensionne les images. Déposez un dossier entier ou une seule image, choisissez vos réglages, et elle les traite toutes d’un coup. Vous pouvez enregistrer vos réglages comme préréglage pour la prochaine fois et choisir où vont les résultats. Une fois terminé, vous pouvez comparer la taille des fichiers avant et après.

Tout se passe sur votre Mac. Rien n’est envoyé, aucun compte à créer, et l’app ne collecte aucune statistique.

DES PRÉRÉGLAGES QUI RETIENNENT VOS RÉGLAGES
• Enregistrez en JPEG ou PNG, ou gardez le format d’origine
• Réglez la qualité de 0 à 100, ou passez en sans perte
• Limitez la largeur, la hauteur ou le grand côté. Les proportions restent intactes et rien n’est jamais agrandi
• Conservez les métadonnées comme EXIF, GPS, IPTC et XMP, ou supprimez-les
• Quatre préréglages sont fournis : Équilibré (conversion en JPEG), Web, Petit et Captures d’écran (conversion en PNG). Modifiez-les, dupliquez-les, réorganisez-les et gardez-en jusqu’à 20
• Passez d’un préréglage à l’autre avec Commande-1 à Commande-9. Modifié par erreur ? Il suffit d’annuler

OÙ VONT LES FICHIERS ALLÉGÉS
• Remplacez les originaux. Pour plus de sécurité, Underpressured peut placer chaque original dans la Corbeille au lieu de l’écraser
• Ou exportez des copies dans le dossier de votre choix. Les dossiers déposés gardent leurs sous-dossiers
• Underpressured n’écrase jamais un fichier existant. Il ajoute un suffixe, par exemple photo-2.jpg
• Les fichiers enregistrés conservent les dates, les tags Finder et les autorisations de l’original
• Chaque résultat passe d’abord par un fichier temporaire, et Underpressured vérifie que l’original n’a pas changé avant d’enregistrer

FORMATS
Ouvre JPEG, PNG, HEIC, WebP, TIFF, AVIF et JPEG XL. Enregistre en JPEG et PNG. Les GIF, RAW, images animées et TIFF multipages ne sont pas pris en charge.

SOUS LE CAPOT
• jpegli écrit des JPEG progressifs. En mode sans perte, les JPEG sont réécrits sans réencoder leurs pixels
• La réduction de palette allège les PNG avec perte sans descendre sous une qualité minimale
• oxipng compresse les PNG sans perte sans modifier un seul pixel
• Le redimensionnement utilise un filtre de Lanczos en lumière linéaire
• Les profils colorimétriques sont conservés. Les images CMJN sont converties en sRVB lors du réencodage

IL SAIT QUAND S’ARRÊTER
• Si la compression agrandit un fichier, l’original est conservé et l’image est marquée « Déjà optimale »
• Les images déjà optimisées avec les mêmes réglages sont ignorées
• Les fichiers invisibles, les paquets et tout ce qui n’est pas une image restent intacts

CONÇU POUR LE MAC
• Déposez des fichiers ou des dossiers sur la fenêtre ou sur l’icône du Dock, utilisez Fichier > Ouvrir ou choisissez « Ouvrir avec » dans le Finder
• Chaque fichier optimisé affiche un petit aperçu dans la liste. Les fichiers en attente, ignorés ou en échec affichent une icône d’état, et si vous déplacez ou supprimez un fichier de sortie, la liste indique qu’il n’est plus disponible. Vous pouvez désactiver les aperçus dans les Réglages
• Prévisualisez les résultats avec Coup d’œil, ouvrez-les ou affichez-les dans le Finder
• Filtrez les résultats : optimisées, ignorées, en échec ou annulées
• Vous changez d’avis ? Annuler arrête toute la file, même en pleine analyse d’un dossier, et Underpressured supprime les fichiers à moitié écrits
• Votre Mac reste éveillé pendant le traitement de la file
• Une notification vous prévient quand un lot est terminé. Par défaut, elle n’apparaît que si Underpressured est en arrière-plan, et vous pouvez changer ce réglage
• L’icône du Dock peut aussi rebondir une fois quand un lot se termine en arrière-plan
• Parle anglais, espagnol, portugais du Brésil, allemand, français, arabe, japonais et chinois simplifié

Underpressured est gratuit et open source, sous licence MIT.

## Keywords

jpeg,png,heic,webp,avif,jxl,optimiser,réduire,taille,lot,convertir,photo,web,capture,sans perte

## What's New

La liste des fichiers affiche maintenant un petit aperçu de chaque image optimisée. Les fichiers en attente, en cours, ignorés ou en échec affichent à la place une icône d’état. Si vous déplacez ou supprimez un fichier de sortie, sa ligne indique qu’il n’est plus disponible. Pour masquer les aperçus, allez dans Réglages > Général > Liste des fichiers.

Deux nouvelles options de notification dans Réglages > Général :
• Faire rebondir une fois l’icône du Dock quand le traitement se termine en arrière-plan
• Recevoir la notification même quand Underpressured est au premier plan

Corrections :
• Annuler arrête désormais tout de suite l’analyse d’un dossier, sans le lire en entier d’abord
• Une erreur de l’optimiseur PNG ne ferme plus l’app. L’image est alors enregistrée avec l’encodeur PNG standard de macOS
• Les PNG avec perte n’occupent plus plusieurs fois la mémoire prévue. Underpressured traite donc moins de grands PNG à la fois
