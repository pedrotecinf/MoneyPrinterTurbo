# OpenAI - ChatGPT (Native OAuth)

Este provider opcional registra o MoneyPrinterTurbo usando o
[fluxo oficial Sign in with ChatGPT](https://developers.openai.com/siwc/token-sharing-open-source/sign-in) da OpenAI.
Selecione **OpenAI - ChatGPT (Native OAuth)** explicitamente nas configurações do LLM. O
ID de configuração é `openai_chatgpt`; ele usa o plano do ChatGPT autorizado pelos
endpoints públicos `/v1/models` e `/v1/responses`, sem API key nem Codex CLI.

## Compatibilidade e elegibilidade

O provider **OpenAI - Codex** (`openai_codex`) que já existe mantém o login por código
de dispositivo, o catálogo de modelos, as chaves de configuração e as credenciais. A atualização não
seleciona o OAuth nativo, não reinterpreta as credenciais de dispositivo e não obriga quem já usa o Codex
a fazer login de novo. Os dois providers têm configurações de modelo independentes.

O OAuth nativo exige uma conta/workspace elegível e permissão para usar o plano do
ChatGPT dela. Uma conta que funciona com o provider de código de dispositivo pode não conseguir
autorizar este fluxo separado. Uma página de consentimento com o botão Continuar desativado
não necessariamente se resolve com um novo login. Não deduza a elegibilidade só pelo nome
do plano nem considere que o resultado de uma conta vale para todas as contas Free.
Veja as [orientações de elegibilidade e recuperação](https://developers.openai.com/siwc/token-sharing-open-source/errors-and-recovery) da OpenAI.

Se a autorização nativa não estiver disponível, selecione outro provider explicitamente.
Nem falhas de autorização nem falhas de inferência trocam para o Codex ou para cobrança por API key.
Login, cancelamento e desconexão nativos nunca alteram as credenciais do fluxo de dispositivo.

## Login local

1. Rode o MoneyPrinterTurbo e selecione **OpenAI - ChatGPT (Native OAuth)**.
2. Escolha **Continuar com ChatGPT** e abra a página de autorização da OpenAI.
3. Faça login e autorize este aplicativo. O navegador volta para um listener temporário
   `http://127.0.0.1:<port>/auth/callback` controlado pelo processo Python.
4. Volte para as configurações, selecione um modelo listado para a conta e teste a conexão
   ou gere um roteiro e palavras-chave.

O navegador e o runtime Python precisam rodar no mesmo computador. Esta implementação
não tem encaminhamento remoto de callback nem transferência de credenciais para Docker/VMs remotas.
Selecionar o OAuth nativo numa WebUI acessada remotamente não torna o callback
alcançável. Use o provider Codex, disponível à parte, onde esse fluxo funcionar,
ou configure outro provider explicitamente. Os serviços de voz e vídeo continuam
configurados separadamente.

## Registros e armazenamento

O registro inicial usa `dynamic_agent_client`, o nome do aplicativo e um
ID de host estável da instalação. Logins seguintes reutilizam o client ID emitido. Cada
tentativa usa state, nonce e PKCE novos. São verificados a assinatura do ID token, o emissor, o público,
a expiração, o nonce e a identidade que retorna. A inferência exige o escopo concedido
`chatgpt.tokens.use.direct`.

Os armazenamentos dentro da raiz do runtime (`MPT_HOME`, quando definido) são separados:

| Provider | Arquivo de credenciais | Configuração do modelo |
| --- | --- | --- |
| Codex com código de dispositivo | `storage/auth/openai_codex.bin` | `openai_codex_model_name` |
| ChatGPT com OAuth nativo | `storage/auth/openai_chatgpt.bin` | `openai_chatgpt_model_name` |

O Windows usa DPAPI no escopo do usuário; no Unix, a gravação usa permissões privadas. As gravações
nativas são atômicas. Discovery/JWKS rodam antes de entrar na seção crítica de refresh;
a troca do token rotativo e a persistência continuam serializadas entre processos.
Depois de obter o lock, quem estava esperando recarrega as credenciais mais recentes em vez de
fazer refresh do token antigo de novo. A disputa pelo lock é recuperável e não apaga as
credenciais. Os controles da conta têm uma espera curta e limitada pelo lock e uma ação de tentar de novo;
os caminhos de requisição dividem o tempo restante com o refresh e as esperas pelo lock.

**Desconectar ChatGPT** tenta revogar e apaga os tokens da conta nativa selecionada,
mantendo o registro e a identidade do host. Se não for possível confirmar a revogação,
confira o aplicativo conectado nas configurações do ChatGPT.

### Usuários da prévia do PR anterior

O commit `8bab424` gravava as credenciais nativas v2 no caminho antigo do Codex. Quem
de fato testou essa prévia pode copiar esse registro explicitamente com:

```shell
uv run python scripts/accept_chatgpt_oauth.py --import-preview
```

A importação exige um registro nativo v2 válido e que o destino nativo não exista. Ela
preserva o registro e o ID de host, nunca converte credenciais de dispositivo, nunca
sobrescreve um armazenamento nativo existente e mantém o arquivo de origem. Em seguida, o comando
roda as verificações de modelo e de geração com a conta importada; atualizações normais
não precisam dele. Para importar sem inferência, chame
`chatgpt_auth.import_preview_credentials()` numa sessão Python local.

Depois de uma importação bem-sucedida, o arquivo da prévia anterior continua ocupando o caminho
do Codex. Se você voltar a usar o provider Codex original, use o controle de desconexão dele para
apagar esse registro da prévia e depois conclua o login por código de dispositivo. Um token de dispositivo
que já foi sobrescrito pela prévia anterior não pode ser reconstruído. Nenhuma configuração de provider
é trocada automaticamente.

## Aceite reproduzível com conta real

O script manual roda os pontos de entrada reais do projeto com um tema fixo e não sensível,
um vídeo sobre caminhada. Ele não faz parte da CI automática e consome a cota do plano
do ChatGPT da conta selecionada. Numa máquina local com uma conta elegível:

```shell
uv run python scripts/accept_chatgpt_oauth.py --login --disconnect
```

Opcionalmente, passe `--model <account-listed-slug>` e `--output <report.json>`.
Sem `--model`, é usado o primeiro modelo retornado. O caminho padrão do relatório é
`storage/acceptance/chatgpt-native-<UTC timestamp>.json`. O script não
altera o `config.toml` nem cai para outro provider. `--disconnect` revoga e
apaga a sessão nativa ativa depois que as verificações de inferência dão certo.

O relatório contém:

- timestamp UTC, SO/Python, commit e se o checkout tem alterações locais;
- se a autorização no navegador rodou e se a permissão do plano foi concedida;
- os IDs de modelo listados para a conta e o modelo selecionado;
- a saída real de `llm.generate_script` e `llm.generate_terms`, o status HTTP,
  os IDs de requisição quando fornecidos e os metadados de `response.completed`;
- refresh forçado, continuidade do registro e uma requisição concluída depois do refresh;
- confirmação da revogação, limpeza dos tokens locais e recusa da inferência
  sem login, sem enviar requisição à API.

IDs de requisição/resposta ausentes são registrados como `null`, nunca inventados. Respostas
de token, claims de identidade, URLs/códigos de autorização, valores de PKCE, cookies e
cabeçalhos arbitrários não são exportados. O diagnóstico de requisições fica desativado neste
script; o trace opcional dele usa uma allowlist de metadados da API. Uma execução sem
login novo no navegador ou sem desconexão é marcada como `partial`, não como aprovação completa.
Se a conta não conseguir autorizar, o relatório registra a falha sem alterar
outros providers. Faça uma execução nova depois de mudanças na implementação; o aceite da prévia anterior
não é evidência do comportamento real do provider revisado.

## Regressões automatizadas

Rode juntos os testes originais do Codex e os novos testes nativos. Os testes nativos usam
credenciais e identidades assinadas sintéticas. A suíte de concorrência inicia
interpretadores Python independentes e um servidor HTTP local lento para verificar se a
interface se recupera, se esperas que falham preservam as credenciais, se os prazos são limitados e se um
token rotativo disputado é trocado uma única vez. Os testes do script de aceite exercitam
os pontos de entrada reais do LLM com respostas HTTP sintéticas e verificam a remoção de dados sensíveis do relatório;
eles não comprovam elegibilidade nem acesso real à API.

## Aceite local registrado

[Windows / Python 3.11.15, 2026-10-27](validation/chatgpt-native-oauth-windows-2026-10-27.json)
registra uma autorização nova no navegador, oito modelos listados para a conta, geração completa
de roteiro/palavras-chave usando `gpt-6.1-sol`, refresh e uma requisição seguinte concluída,
revogação confirmada e uma requisição sem login bloqueada. Os IDs de resposta estão
incluídos; o cabeçalho `x-request-id` não veio e está registrado como `null`.

O roteiro gerado também foi renderizado num vídeo 1080p de 18,47 segundos usando materiais
de teste locais, modo sem narração e legendas, com uma verificação de decodificação completa bem-sucedida.
Os serviços externos de TTS e de bancos de mídia não foram exercitados. As verificações no navegador cobriram
a separação dos providers e as configurações sem login, enquanto as verificações reais de modelo/inferência
rodaram pelo script de aceite e pelos pontos de entrada reais de LLM do projeto.
Era uma working tree sem commit baseada em `8bab424`; o relatório inclui
hashes dos arquivos-fonte para identificar a implementação testada.
