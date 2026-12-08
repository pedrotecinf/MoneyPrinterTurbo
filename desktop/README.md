# MoneyPrinterTurbo para desktop

A versão desktop usa o Tauri para rodar a interface Streamlit existente. O pacote do app inclui Python, as dependências do projeto, FFmpeg, ffprobe e os recursos padrão.

| Sistema | Pacote | Como iniciar |
| --- | --- | --- |
| macOS 14 ou mais recente, Apple Silicon | `MoneyPrinterTurbo-v<versão>-macos-arm64.zip` | Descompacte e abra o `MoneyPrinterTurbo.app`. Você também pode movê-lo para a pasta "Aplicativos". |
| Windows x64 | `MoneyPrinterTurbo-v<versão>-windows-x64.zip` | Descompacte a pasta inteira e dê um clique duplo em `MoneyPrinterTurbo.exe`. No uso do dia a dia, permissões de usuário comum bastam. |
| Ubuntu 22.04 x64 | `MoneyPrinterTurbo-v<versão>-ubuntu-x64.zip` | Descompacte com `unzip` e execute o `bin/mpt-desktop` que fica dentro da pasta. |

- No macOS, é usado o WKWebView do próprio sistema.
- O Windows precisa do WebView2 Runtime já instalado no sistema. O pacote portátil já traz as bibliotecas de runtime do Visual C++ necessárias.
- O Ubuntu precisa das bibliotecas de runtime do GTK 3 e do WebKitGTK 4.1 do sistema.
- Os recursos em nuvem precisam de internet e da API Key correspondente. Os pesos do modelo Whisper podem ser baixados no primeiro uso. Serviços como Redis, Ollama e Kokoro só são necessários quando você usa o recurso correspondente.

## Janela e armazenamento

A janela padrão tem 1360 × 930 pixels lógicos e diminui automaticamente quando há menos espaço disponível. Quando a largura da área visível chega a 1360 pixels, são exibidas quatro colunas. No macOS, depois de fechar a janela, você pode reabri-la pelo Dock; use `⌘Q` para sair. No Windows, ao fechar a janela, o app pede confirmação para sair.

Os vídeos finalizados, o cache de materiais e os arquivos temporários ficam, por padrão, em `MoneyPrinterTurbo/storage` dentro da pasta "Documentos". Você pode abrir ou alterar a pasta de armazenamento em "Configurações → Geral". A alteração vale depois de reiniciar, e os arquivos existentes continuam na pasta original. As configurações do app e o log de inicialização `backend.log` ficam na pasta de dados do usuário de cada plataforma. Para desenvolvimento e testes, você pode apontar uma pasta de dados separada definindo `MPT_HOME` com um caminho absoluto.

## Build a partir do código-fonte

Execute os comandos a partir da raiz do projeto. Todas as plataformas precisam de uv e de Rust 1.90 ou mais recente.

### macOS

Requer as Command Line Tools do Xcode, o Tauri CLI 2 e um `ffprobe` arm64 independente que rode no macOS 14. O build usa o `ffmpeg` que vem com o `imageio-ffmpeg` do lockfile do Python.

```sh
MPT_MEDIA_TOOLS_DIRECTORY=/path/to/ffprobe-bin sh desktop/build-macos.sh
```

O app é gerado em `storage/desktop/target/release/bundle/macos/MoneyPrinterTurbo.app`. Builds locais a partir do código-fonte usam assinatura ad hoc.

### Windows

Requer o target `x86_64-pc-windows-msvc` do Rust, as ferramentas C++ x64 e os pacotes redistribuíveis do Visual Studio, além de uma pasta com `ffmpeg.exe` e `ffprobe.exe` para Windows x64. Execute no prompt de comando do desenvolvedor x64 do Visual Studio:

```powershell
powershell -File desktop/build-windows.ps1 -MediaToolsDirectory 'C:\ffmpeg\bin'
```

A pasta portátil e o ZIP são gerados em `storage/desktop/windows-x64/dist/`. Use `-OutputRoot` para escolher outra pasta.

### Ubuntu

Requer um compilador C, pkg-config, zip, as bibliotecas de desenvolvimento do GTK 3 e do WebKitGTK 4.1, além de um `ffprobe` Linux x64 independente que rode no Ubuntu 22.04.

```sh
MPT_MEDIA_TOOLS_DIRECTORY=/path/to/ffprobe-bin sh desktop/build-ubuntu.sh
```

O arquivo compactado é gerado em `storage/desktop/ubuntu/`.

## Release oficial

- No macOS, assine o app e o código nativo incluído no pacote com Developer ID Application e envie para a notarização da Apple. Anexe o ticket de notarização ao `.app` e só depois gere o ZIP final.
- No Windows, aplique ao `MoneyPrinterTurbo.exe` final uma assinatura Authenticode com carimbo de data e hora. Depois que a verificação da assinatura passar, gere o ZIP portátil.
- Gere os checksums SHA-256 dos arquivos finais de download de cada plataforma. Descompacte e abra o pacote no sistema de destino para confirmar que a interface e as ferramentas de mídia incluídas funcionam normalmente.
