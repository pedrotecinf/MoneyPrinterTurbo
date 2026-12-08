# OpenAI - Codex

Selecione **OpenAI - Codex** nas configurações do provider de LLM e escolha **Conectar ChatGPT
com um código**. Abra a página de autorização da OpenAI, digite o código exibido e
aprove o acesso. A interface verifica a confirmação automaticamente. O login por código de dispositivo
precisa estar habilitado na conta. Use **Testar conexão do modelo** depois de conectar e
selecionar um modelo.

Este provider usa a cota do Codex da assinatura do ChatGPT conectada para
texto e, opcionalmente, para geração de imagens. Não é preciso API key, instalação do Codex CLI nem credenciais
compartilhadas da CLI. A voz e a renderização de vídeo continuam com os providers que já usam.

## Fonte de materiais de imagem

Escolha **Imagens OpenAI - Codex** em **Imagem por IA** na Fonte do vídeo. Nas Configurações,
a seção APIs de geração de imagens por IA tem um seletor próprio de modelo Responses e
um timeout de requisição (`codex_image_model_name`, `codex_image_timeout`). Não há
modelo padrão. O catálogo lista candidatos, não o acesso a imagens específico da conta;
o modelo Responses selecionado precisa suportar a ferramenta de geração de imagens para a conta.
A ferramenta escolhe o motor de imagem; não troque o ID do modelo Responses pelo nome de um
motor GPT Image.

Texto e imagens compartilham uma conta do ChatGPT e um login por código de dispositivo. Conectar
pelas configurações de imagem também conecta o LLM, e uma sessão de LLM existente é
reaproveitada automaticamente. Desconectar remove a sessão compartilhada dos dois. O
provider de LLM e o modelo dele continuam independentes da fonte de imagens e do modelo dela.

O Codex produz materiais em PNG pelo caminho existente de imagem para vídeo, incluindo
os efeitos estático/zoom e o tratamento de duração já existentes. Ele não muda a geração de roteiro,
palavras-chave ou narração. Cada imagem consome a cota da conta. Se o resultado de uma
requisição for incerto, inválido ou não puder ser salvo/renderizado, o job para
sem gerar uma substituta automaticamente. Só um 401 explícito permite
um único refresh coordenado do token com nova tentativa. Um logout ou troca de conta invalida
o trabalho de imagem na fila e em andamento da autorização anterior.

## Modelos

O seletor busca `https://models.dev/api.json` e aplica as mesmas regras de compatibilidade
do [Jarvys](https://github.com/Hackerprod/Jarvys). O catálogo público não é uma
verificação de direito de uso específica da conta. Não há modelo padrão fixo: escolha um ID
da lista. Os IDs de modelo são preservados exatamente como estão ao enviar requisições.

O catálogo fica em cache local por 24 horas. **Atualizar modelos** ignora o cache.
Se a atualização falhar, o último catálogo válido continua disponível. Sem cache,
a interface permite digitar um ID de modelo manualmente. Um modelo selecionado antes que
não esteja no catálogo atualizado é mantido, em vez de trocar de modelo sem aviso.
As requisições do catálogo não levam credenciais do ChatGPT.

## Credenciais e erros

As credenciais ficam em `storage/auth/openai_codex.bin`, fora do Git e do
arquivo de configuração. O Windows usa criptografia DPAPI no escopo do usuário; os outros sistemas usam
um arquivo privado. Os tokens são atualizados sob um lock para evitar o uso simultâneo de
refresh tokens rotativos. O provider nunca importa nem altera as credenciais
usadas pelo app desktop ou pela CLI do Codex. **Desconectar ChatGPT** remove as credenciais
locais deste app; ele não revoga outras sessões.

O trabalho de imagem fica vinculado à conta que o enviou e a uma revisão de login persistente.
Processos que compartilham a pasta do runtime coordenam mudanças de credenciais e refresh
com um lock de arquivo. Desconectar ou fazer login de novo invalida trabalhos de imagem antigos,
inclusive com um novo login na mesma conta; o refresh normal preserva a revisão.
Credenciais existentes são migradas de forma atômica, sem exigir novo login.

As requisições ficam restritas aos endpoints de autorização da OpenAI e de Responses do Codex,
sem seguir redirecionamentos. Só a saída de Responses concluída é aceita; streams
parciais e corpos de erro brutos do provider não são expostos como texto gerado. Um 401
dispara no máximo um refresh do token com nova tentativa. Os controles e mensagens de autenticação e do seletor de modelo
usam o sistema de localização existente do app nos 14 idiomas
suportados. As dicas estendidas de configuração do provider seguem a convenção do projeto de chinês
e inglês.

O protocolo de código de dispositivo e de Responses foi estudado no Jarvys e implementado
de forma independente em Python. Veja também a [documentação de autenticação da OpenAI](https://learn.chatgpt.com/docs/auth).

## Validação

Os testes cobrem login pendente, cancelado e expirado, persistência criptografada no Windows,
refresh simultâneo de token, nova tentativa após 401, respostas SSE completas e incompletas,
filtragem do catálogo, persistência do cache, atualização e recuperação de indisponibilidade, e os controles
traduzidos do Streamlit. O login com conta real também foi confirmado pelo usuário durante
testes locais. Os testes automatizados usam credenciais sintéticas.

### Aceite reproduzível de imagem real

O acesso a imagens é separado do acesso a texto: o modelo Responses selecionado e a
conta conectada precisam ter permissão para usar `image_generation` na rota do Codex.
A presença de um modelo no catálogo público, uma requisição de texto bem-sucedida ou só o nome
do plano não comprovam esse acesso. O provider separado **ChatGPT (Native OAuth)**
não fornece a sessão do Codex usada por esta fonte de imagens.

Faça login uma vez pelo **OpenAI - Codex** na WebUI e depois rode o script de aceite
a partir da mesma instalação e da mesma pasta do runtime. Se usar `MPT_HOME`,
mantenha o mesmo valor para a WebUI e para o script. Instale antes as dependências travadas
com `uv sync --frozen`; o FFmpeg precisa estar disponível pela configuração normal
de FFmpeg do app.

```sh
uv run python scripts/accept_codex_image.py --model "<exact Responses model ID>" --output storage/acceptance/codex-image.json --plan pro --confirm-image-generation
```

`--model` é obrigatório e é enviado sem alteração. Por exemplo, para reproduzir a
recusa relatada para `gpt-5.6-luna`, informe exatamente esse ID. O script não
tenta outros modelos nem providers. `--plan` é opcional e serve de contexto informado pelo próprio usuário; não
é um direito de uso verificado e não garante acesso a imagens.

`--confirm-image-generation` pede explicitamente uma imagem real usando a cota da
conta compartilhada. Não há geração de imagem extra para as verificações estático/zoom:
as duas renderizam o PNG recebido. O transporte normal pode fazer refresh e tentar de novo
uma vez após um HTTP 401 explícito. Outras falhas encerram a execução sem gerar de novo.
O timeout da requisição é de 300 segundos por padrão (`--timeout`), e cada renderização com
sua verificação de decodificação tem limite de 120 segundos.

O script usa `capture_context` → `generate_images_codex` → `request_image`.
Ele só informa sucesso depois de observar uma resposta concluída e um resultado concluído
da ferramenta de imagem, decodificar o PNG retornado e decodificar frames dos dois
clipes renderizados de dois segundos. Os arquivos gerados são gravados ao lado do relatório JSON.

O relatório contém o modelo exato pedido, as versões de SO/Python/pacotes/FFmpeg,
a revisão do código-fonte, o status HTTP e os IDs de requisição quando disponíveis, os IDs de resposta/ferramenta
e o estado de conclusão, o tamanho/hash/dimensões da imagem e as evidências de decodificação e
duração do estático/zoom. IDs ausentes do servidor continuam ausentes ou null. Uma requisição com falha
gera um código de saída diferente de zero e um relatório sanitizado; a conhecida recusa HTTP 400
de `tool_choice`/ferramenta de imagem ausente é identificada sem copiar o corpo
bruto. Os relatórios nunca incluem tokens, IDs de conta, URLs de autorização, prompts
arbitrários, base64 da imagem nem mensagens brutas de exceção do provider/transporte.

Compartilhe o relatório JSON depois de conferi-lo; mantenha credenciais e mídia gerada fora
dos commits. Um relatório bem-sucedido comprova aquela combinação de modelo e conta naquele
momento, não a disponibilidade para todas as contas ou modelos.

### Aceite registrado de imagem real

O caminho normal de materiais de imagem foi testado com uma sessão existente de código de dispositivo do Codex
e um plano Pro informado pelo próprio usuário. Estes relatórios registram geração bem-sucedida,
IDs de resposta/ferramenta, hashes e dimensões dos PNGs decodificados e renderizações estático/zoom
de dois segundos decodificadas. Eles não contêm credenciais nem identificadores de conta:

- [Aceite do gpt-5.6-luna](validation/codex-image-gpt-5.6-luna-2026-10-28.json)
- [Aceite do gpt-6-luna](validation/codex-image-gpt-6-luna-2026-10-28.json)

Cada relatório identifica o commit limpo do código-fonte e as versões de runtime relevantes.
Nenhuma das respostas trouxe cabeçalho de ID de requisição. O sucesso nesta conta não
comprova acesso para todas as contas nem explica o HTTP 400 de outra instalação.
O script de aceite preserva uma classificação de falha limitada e sanitizada
quando um endpoint recusa a mesma requisição; ele nunca troca de modelo automaticamente.
