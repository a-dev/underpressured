# Store listing (pt-BR)

## Name

Underpressured

## Subtitle

Comprima e redimensione fotos

## Promotional text

Comprima e redimensione uma pasta inteira de imagens de uma vez. Escolha uma predefinição e veja a pré-visualização de cada arquivo e quanto encolheu. Tudo no seu Mac.

## Description

O Underpressured é um app gratuito e de código aberto para Mac que comprime, converte e redimensiona imagens. Solte uma pasta inteira ou uma única imagem, escolha as configurações e ele processa tudo de uma vez. Você pode salvar as configurações como predefinição para a próxima vez e escolher para onde vão os resultados. No final, dá para comparar o tamanho dos arquivos antes e depois.

Tudo roda no seu Mac. Nada é enviado, não é preciso criar conta e o app não coleta dados de uso.

PREDEFINIÇÕES QUE LEMBRAM SUAS CONFIGURAÇÕES
• Salve em JPEG ou PNG, ou mantenha o formato original
• Defina a qualidade de 0 a 100, ou use Sem perdas
• Limite a largura, a altura ou o lado maior. A proporção é mantida e nada é ampliado
• Mantenha metadados como EXIF, GPS, IPTC e XMP, ou remova-os
• Quatro predefinições vêm incluídas: JPEG equilibrado, Web, Pequena e Capturas de tela PNG. Edite, duplique e reordene, e guarde até 20
• Alterne entre predefinições com Command-1 a Command-9. Alterou uma sem querer? É só desfazer

PARA ONDE VÃO OS ARQUIVOS MENORES
• Substitua os originais. Se quiser uma rede de segurança, o Underpressured pode mover cada original para o Lixo em vez de sobrescrevê-lo
• Ou exporte cópias para uma pasta à sua escolha. As pastas soltas mantêm suas subpastas
• O Underpressured nunca sobrescreve um arquivo existente. Ele adiciona um sufixo, como foto-2.jpg
• Os arquivos salvos mantêm as datas, as etiquetas do Finder e as permissões do original
• Cada resultado vai primeiro para um arquivo temporário, e o Underpressured confere se o original não mudou antes de salvar

FORMATOS
Abre JPEG, PNG, HEIC, WebP, TIFF, AVIF e JPEG XL. Salva em JPEG e PNG. Não há suporte para GIF, RAW, imagens animadas ou TIFF com várias páginas.

POR DENTRO
• jpegli grava JPEGs progressivos. No modo Sem perdas, os JPEGs são reescritos sem recodificar os pixels
• A redução de paleta diminui PNGs com perdas sem cair abaixo de um piso de qualidade
• oxipng comprime PNGs sem perdas sem alterar nenhum pixel
• O redimensionamento usa um filtro Lanczos em luz linear
• Os perfis de cor são mantidos. Imagens CMYK são convertidas para sRGB na recodificação

SABE A HORA DE PARAR
• Se a compressão aumentaria o arquivo, o original fica como está e a imagem é marcada como "Já está ideal"
• Imagens já otimizadas com as mesmas configurações são puladas
• Arquivos ocultos, pacotes e tudo o que não é imagem ficam intocados

FEITO PARA O MAC
• Solte arquivos ou pastas na janela ou no ícone do Dock, use Arquivo > Abrir ou escolha "Abrir com" no Finder
• Cada arquivo otimizado aparece na lista com uma pequena pré-visualização. Arquivos aguardando, pulados ou com falha mostram um ícone de status, e um arquivo de saída movido ou apagado aparece como não disponível. Dá para desativar as pré-visualizações nos Ajustes
• Veja os resultados no Quick Look, abra-os ou mostre-os no Finder
• Filtre os resultados: otimizadas, puladas, com falha ou canceladas
• Mudou de ideia? Cancelar interrompe a fila inteira, até no meio da leitura de uma pasta, e o Underpressured apaga os arquivos incompletos
• O Mac não entra em repouso enquanto a fila roda
• Quando um lote termina, uma notificação avisa. Por padrão, ela só aparece com o Underpressured em segundo plano, e você pode mudar isso
• O ícone do Dock também pode saltar uma vez quando um lote termina em segundo plano
• Fala inglês, espanhol, português do Brasil, alemão, francês, árabe, japonês e chinês simplificado

O Underpressured é gratuito e de código aberto, com licença MIT.

## Keywords

jpeg,png,heic,webp,avif,jxl,otimizar,reduzir,tamanho,lote,converter,foto,web,captura,sem perdas

## What's New

A lista de arquivos agora mostra uma pequena pré-visualização de cada imagem otimizada. Arquivos aguardando, em processamento, pulados ou com falha mostram um ícone de status. Se você mover ou apagar um arquivo de saída, a linha dele avisa que o arquivo não está mais disponível. Para desativar as pré-visualizações, vá em Ajustes > Geral > Lista de arquivos.

Duas novas opções de notificação em Ajustes > Geral:
• Fazer o ícone do Dock saltar uma vez quando o processamento terminar em segundo plano
• Receber a notificação mesmo com o Underpressured em primeiro plano

Correções:
• Cancelar agora interrompe na hora a leitura de uma pasta, em vez de ler a pasta inteira antes
• Um erro no otimizador de PNG não fecha mais o app. Nesse caso, a imagem é salva com o codificador PNG padrão do macOS
• PNGs com perdas não usam mais várias vezes a memória prevista. Agora o Underpressured processa menos PNGs grandes ao mesmo tempo
