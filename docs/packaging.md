# Pacote pip e publicação no PyPI

O pacote de distribuição se chama `mpt`; o projeto continua se chamando MoneyPrinterTurbo. A versão atual do código-fonte é `1.3.10`,
já publicada no [PyPI](https://pypi.org/project/mpt/1.3.10/) com wheel e sdist.
Arquivos publicados não podem ser sobrescritos: mudanças futuras no código exigem subir a versão e refazer o build e a validação.

## Build e instalação

Requer Python 3.11 ou mais recente. As dependências são resolvidas e instaladas junto com a wheel. O FFmpeg do sistema tem
prioridade, mas também dá para usar o binário fornecido pelo imageio-ffmpeg.

Para instalar a partir do PyPI e iniciar:

```sh
python -m pip install mpt
mpt webui
mpt cli --help
```

Build e validação locais:

```sh
uv build --out-dir storage/package/mpt-dist
python -m pip install ./storage/package/mpt-dist/mpt-1.3.10-py3-none-any.whl
mpt --help
mpt webui
mpt cli --help
```

Antes do upload oficial, confirme a conta do PyPI, a versão de destino e o hash dos pacotes, e evite fazer upload em lote de uma pasta
misturada com pacotes antigos. Cada publicação exige autorização explícita do usuário e não acontece automaticamente com commit ou push do código.

## Verificações antes de publicar

```sh
uvx twine check --strict \
  storage/package/mpt-dist/mpt-1.3.10-py3-none-any.whl \
  storage/package/mpt-dist/mpt-1.3.10.tar.gz
```

Confira a página de descrição no PyPI, os metadados do pacote e se as dependências instalam, e gere um vídeo completo num ambiente virtual novo.
A publicação oficial só acontece depois de autorização explícita para o upload. Usuário e senha da conta, códigos de verificação e API Token nunca vão para o repositório,
para exemplos de comando nem para logs. Os READMEs de cada idioma trazem as instruções de instalação para o usuário, e a descrição do PyPI é mantida à parte em
`docs/pypi-description.md`. Atualizar a documentação do repositório não altera automaticamente a página de descrição já publicada no PyPI.

`mpt webui` escuta por padrão só em `127.0.0.1`, escolhe uma porta livre a partir da 8501 e abre o navegador automaticamente.
Use `--host` e `--port` para definir o endereço e `--headless` para não abrir o navegador:

```sh
mpt webui --port 8503 --headless
```

A CLI reaproveita os parâmetros, o pipeline de tarefas, os códigos de saída e a saída JSON do `python cli.py`. Exemplo completo offline:

```sh
mpt cli --video-script "A short video from local materials." \
  --video-source local --video-materials /absolute/path/clip.mp4 \
  --custom-audio-file /absolute/path/narration.wav \
  --no-subtitle-enabled --bgm-type none
```

Recursos online como roteiro, materiais e TTS continuam precisando da configuração, das chaves e da conexão de rede de cada serviço. O modelo Whisper
é carregado sob demanda e não vai na wheel. O log da CLI vai para stderr e, em caso de sucesso, o stdout traz um JSON com o caminho do vídeo.

## Configuração e dados

Ao rodar a partir do código-fonte, continua valendo a raiz do projeto. A versão instalada não depende do diretório de trabalho atual; a pasta de execução padrão é:

| Plataforma | Pasta de execução |
| --- | --- |
| macOS | `~/Library/Application Support/MoneyPrinterTurbo` |
| Windows | `%LOCALAPPDATA%\MoneyPrinterTurbo` |
| Linux | `$XDG_DATA_HOME/MoneyPrinterTurbo`, por padrão `~/.local/share/MoneyPrinterTurbo` |

Você pode definir a pasta de execução explicitamente com `MPT_HOME` (a versão do código-fonte também aceita). Nela ficam:

- `config.toml`: na primeira execução é criado a partir de um modelo sem chaves; inicializações seguintes não sobrescrevem a configuração existente.
- `storage/tasks`: tarefas e vídeos gerados; os demais caches e arquivos enviados ficam em `storage`.
- `resource/fonts`, `resource/songs`: no primeiro uso, recebem uma cópia dos recursos embutidos, e você pode adicionar seus próprios arquivos.
- `models`: lugar para colocar modelos Whisper baixados manualmente.

Os recursos do usuário só são completados com os arquivos que faltam, e atualizações não sobrescrevem arquivos existentes. O pacote inclui duas fontes chinesas padrão,
uma fonte para vietnamita e as músicas de fundo embutidas. As alternativas `STHeitiLight.ttc` e `MicrosoftYaHeiNormal.ttc`
ficam fora do pacote para controlar o tamanho. Se você precisar desses pesos de fonte, coloque-os em `resource/fonts` na pasta de execução.
Os recursos e a aparência originais da versão do código-fonte não mudam.

## Requisitos de validação local

Refaça a wheel a partir do sdist, instale num ambiente virtual novo que não herde os pacotes do sistema, saia da pasta do código-fonte e limpe o
`PYTHONPATH`; depois valide `mpt cli --help`, a página real da WebUI e a geração de vídeo. O vídeo de saída precisa ser
decodificado por completo pelo FFmpeg, e confirme que nem a configuração nem os arquivos gerados foram gravados em site-packages. O pacote de distribuição não pode conter
o `config.toml` da máquina local, chaves, cache, arquivos gerados por tarefas nem instruções locais de colaboração.
