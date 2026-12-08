# Projetos de vídeo locais editáveis

Altere uma cena sem renderizar o episódio inteiro de novo. Esta CLI opcional
tira um snapshot dos materiais e da narração locais já preparados, registra revisões imutáveis e
reaproveita artefatos só quando tanto as dependências quanto a integridade SHA-256 batem.
Ela não faz chamadas de API e não publica vídeos. Os jobs de geração existentes e o
comportamento da WebUI não mudam.

Esta é uma base de revisões/artefatos para as propostas existentes de cena/diretor,
não mais um diretor nem um fluxo com provider pago. Primeiro gere/baixe os
materiais e a narração usando o pipeline de tarefas existente ou as ferramentas que você preferir.
Use os caminhos de saída locais deles abaixo. Mantenha o ID da cena ao substituir a mídia dela;
mude a ordem no manifesto para reordenar o vídeo.

## Requisitos

Python 3.11 ou mais recente e FFmpeg/FFprobe no PATH, incluindo o encoder `libx264`.
As entradas preparadas precisam ser mídias codificadas independentes: MOV/MP4, Matroska/WebM, AVI,
MPEG-TS/vídeo, Ogg, FLV, WAV, MP3, FLAC ou AAC. Playlists HLS/DASH/concat e
mídias com referências externas são recusadas; copiar só uma playlist não guardaria
os segmentos referenciados por ela. Concat só é permitido para listas de montagem
geradas internamente. Protocolos de rede ficam desativados em todas as entradas da renderização.
Não há dependências Python novas. Os projetos são armazenamentos locais de um único host;
sistemas de arquivos de rede com lock pouco confiável não são suportados. Reserve disco suficiente
para os snapshots das fontes, as revisões mantidas e as exportações. Não há limpeza automática
de artefatos nem exclusão de exportações antigas bem-sucedidas.

## Criar, inspecionar e renderizar

Salve `episode.json` ao lado dos seus arquivos preparados:

```json
{
  "project_id": "product-episode",
  "settings": {
    "width": 1080,
    "height": 1920,
    "fps": 30,
    "narration_volume": 1.0,
    "bgm_volume": 0.15
  },
  "scenes": [
    {
      "id": "opening",
      "footage": "opening.mp4",
      "audio": "opening.wav",
      "narration": "Introduce the product."
    },
    {
      "id": "product-detail",
      "footage": "detail.mp4",
      "duration": 5
    }
  ],
  "bgm": "music.mp3"
}
```

```sh
python -m app.services.video_project --project storage/projects/product-episode revise episode.json
python -m app.services.video_project --project storage/projects/product-episode plan
python -m app.services.video_project --project storage/projects/product-episode render
python -m app.services.video_project --project storage/projects/product-episode status
```

Caminhos relativos de arquivos são resolvidos a partir da pasta do manifesto. As fontes são copiadas
para dentro do projeto; editar depois o arquivo original não altera uma revisão
sem você perceber. O ID de revisão exibido pelo `revise` identifica um snapshot imutável
das entradas. `status` informa as etapas concluídas, os artefatos reaproveitados, as falhas e o
caminho da exportação. `project.json` aponta para a revisão atual e para a última exportação
bem-sucedida, que é preservada até uma revisão atual mais nova dar certo.

Em caso de sucesso, `render` e o `status` correspondente incluem `scene_clips` na
ordem da linha do tempo. Cada entrada contém `scene_id`, `path` e `sha256` do
MP4 renderizado. Use esses caminhos para importar clipes individuais num editor
sem cortar a exportação final. Os clipes têm a narração normalizada
ou o silêncio. A mixagem da música de fundo é aplicada à exportação montada.

O áudio define a duração das cenas narradas. Cenas sem narração usam `duration`
(cinco segundos por padrão). As cenas terminam no limite de um frame de vídeo, com silêncio
preenchendo o que sobra depois da narração. Materiais curtos entram em loop; materiais longos
são cortados. O áudio do vídeo de origem é substituído pela narração preparada ou por silêncio.
Todas as saídas de cena usam as mesmas dimensões, a mesma taxa de quadros e áudio estéreo de 48 kHz.
A mixagem final da música de fundo repete a música até a duração da linha do tempo e não abafa
a narração. Volume zero da música de fundo gera uma exportação sem mixagem.

`narration` é um texto de procedência, não um pedido de TTS. Ao mudar a narração, forneça
também o novo áudio preparado; a CLI não consegue verificar se a gravação fala o
texto. Legendas alinhadas por palavra, transições, sobreposições e geração por provider não
foram implementadas neste primeiro renderizador local. A etapa de tempo registra a duração,
não alinhamentos de palavras gerados.

## Substituir, comparar e reaproveitar

Edite só os campos da cena ou da música de fundo afetados e rode `revise` de novo com o mesmo
`project_id` e os mesmos IDs de cena. Use os IDs antigo e novo exibidos para comparar:

```sh
python -m app.services.video_project --project storage/projects/product-episode compare OLD_REVISION NEW_REVISION
python -m app.services.video_project --project storage/projects/product-episode plan
python -m app.services.video_project --project storage/projects/product-episode render
```

| Alteração | Etapas refeitas |
|---|---|
| Materiais de uma cena | Renderização dessa cena, montagem e exportação final |
| Narração/áudio de uma cena | Normalização de áudio, tempo e renderização dessa cena; montagem e exportação |
| Arquivo ou volume da música de fundo | Só a mixagem/exportação final |
| Ordem das cenas | Só montagem e exportação |
| Dimensões/taxa de quadros | Renderização das cenas, montagem e exportação |
| Volume da narração | Áudio, tempo, cenas, montagem e exportação |
| Versão da ferramenta FFmpeg/contrato do renderizador | Uma revisão nova é refeita com a impressão digital de transformação alterada |

O plano explica as dependências alteradas, os artefatos concluídos que faltam e as falhas
de integridade. Artefatos danificados são refeitos a partir de snapshots verificados. Snapshots de fonte
danificados falham de forma segura: crie uma revisão nova a partir da mídia preparada original.
Os caches ficam dentro de um projeto; outro projeto não pode reaproveitá-los implicitamente.
Não há percentuais de economia nem garantias de idempotência para geração paga.

## Cancelamento, falhas e revisões simultâneas

```sh
python -m app.services.video_project --project storage/projects/product-episode cancel
python -m app.services.video_project --project storage/projects/product-episode render --retry
```

Um pedido de cancelamento para o subprocesso de mídia ativo e impede a promoção.
É obrigatório um `--retry` explícito depois de uma renderização que falhou, foi cancelada ou interrompida.
As etapas concluídas e verificadas continuam reaproveitáveis. Uma queda do processo pode deixar o status
como `running`; a nova tentativa confere os artefatos de novo em vez de supor que terminou. Pastas `.work`
temporárias sem commit, deixadas por uma morte abrupta do processo, podem ser apagadas quando
nenhuma renderização estiver ativa. Elas nunca são fonte de artefatos reaproveitáveis confiáveis.

Só um renderizador grava uma revisão por vez. Revisões diferentes podem renderizar
ao mesmo tempo e compartilhar artefatos concluídos imutáveis. Se uma revisão mais nova for
criada enquanto uma mais antiga renderiza, a antiga pode terminar para comparação,
mas não pode substituir a última exportação bem-sucedida do projeto atual. Os locks do SO são liberados
quando o processo morre. Cada comando de mídia externo tem um prazo limitado (600
segundos por padrão, ajustável com `render --stage-timeout`).

Manifestos e registros de artefatos usam substituição atômica de arquivo. Os bytes do artefato são
publicados antes do registro de commit; gravações incompletas nunca são consideradas confiáveis. Uma
impressão digital inclui o contrato do renderizador, as versões de FFmpeg/FFprobe, as configurações relevantes
e os hashes do conteúdo. Campos desconhecidos no manifesto/configurações são recusados,
inclusive credenciais de provider. Guarde aqui só conteúdo público de narração; nenhum
software consegue deduzir se um texto qualquer escrito pelo usuário contém um segredo.

## Configurações de renderização reaproveitáveis por episódio/marca

```sh
python -m app.services.video_project --project storage/projects/product-episode save-preset brand-render.json
python -m app.services.video_project --project storage/projects/next-episode revise next-episode.json --preset brand-render.json
```

Os presets reaproveitam dimensões, taxa de quadros e volume da narração/música de fundo. Eles não contêm
arquivos, IDs de projeto, credenciais, seleções de provider nem promessas de personagens consistentes
gerados por IA. Um preset fornecido substitui as configurações do manifesto.
Os arquivos de cena e a narração continuam explícitos em cada episódio.

## Limite de integração

`VideoProject.create_revision`, `plan`, `render`, `status` e `compare` oferecem o
mesmo contrato de mídia preparada que a CLI. Um futuro diretor aceito pode passar os
caminhos da narração/materiais concluídos, manter os IDs de cena e consumir os comprovantes
de exportação/revisão sem mudar quem é dono do provider. Os registros existentes de resultado criativo
podem referenciar um ID de revisão concluída sem introduzir publicação automatizada
nem tratar desempenho observado como evidência de causa.
