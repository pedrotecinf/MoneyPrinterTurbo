# Log de diagnóstico

Na WebUI, em **Configurações → Configurações da interface → Log de diagnóstico**, escolha o nível de log, ative
**Rastrear parâmetros das solicitações à API** se precisar e clique em **Aplicar configurações de log**. A configuração vale na hora para o serviço atual,
inclusive para os próximos logs das tarefas em andamento. Todas as sessões de navegador do mesmo serviço compartilham essa configuração.
Ativar "Ocultar log" só esconde o log da interface; a saída no terminal continua.

A API, a CLI e a WebUI usam a mesma configuração:

```toml
[diagnostics]
log_level = "INFO"
log_requests = false
```

`log_level` aceita TRACE, DEBUG, INFO, SUCCESS, WARNING, ERROR e CRITICAL.
Se for omitido, vale o `log_level` antigo do nível superior, que por padrão é DEBUG. Depois de editar o arquivo à mão é preciso reiniciar.
O "Aplicar" da WebUI só atualiza na hora o processo atual; ele não altera remotamente outros processos da API ou da CLI.

O rastreamento de requisições é uma chave independente e pode ser ativado até no nível ERROR. Ele vem desligado por padrão e registra:

- ID da requisição, método HTTP, endereço anonimizado e parâmetros da requisição com limite de tamanho.
- Status da resposta (quando disponível) e tempo gasto, ou o tipo da exceção em caso de falha.
- Parâmetros das chamadas ao SDK do LLM. Isso é a entrada do SDK, não o JSON bruto que o SDK acaba enviando;
  as novas tentativas automáticas internas do SDK não aparecem uma a uma. Em requisições com streaming, o tempo só conta até obter a resposta ou o objeto de stream,
  sem incluir o download que vem depois.

A cobertura inclui as requisições feitas explicitamente com `requests` pelo projeto (materiais, vídeo, voz, publicação, login etc.), além das chamadas de texto para
APIs compatíveis com OpenAI, Azure OpenAI, Qwen, Gemini e LiteLLM.
Não são capturados o tráfego de rede do próprio navegador, o corpo das requisições recebidas pela API, os subprocessos da CLI, o WebSocket do Edge TTS
nem outros transportes internos de SDKs. O log normal do app e o nível de log próprio de SDKs de terceiros também não são a mesma chave.

Cabeçalhos de requisição, corpo das respostas e conteúdo de arquivos enviados não são registrados. Chaves, tokens, cookies, senhas e campos de assinatura
são mascarados, os valores dos parâmetros de query das URLs são sempre ocultados e conteúdos como áudio, vídeo e base64 são omitidos. Corpos de requisição
brutos e não estruturados não são registrados. **Prompts e outros parâmetros de negócio podem aparecer no log**: quando terminar a investigação,
desligue o rastreamento e, antes de compartilhar o log, confira se há conteúdo privado nele. O diagnóstico não envia logs para fora
nem faz, repete ou reenvia requisições extras.

O log da CLI continua indo para stderr, e o stdout segue em JSON legível por máquina. O log de tarefas da WebUI mantém o filtro por thread
e o limite de linhas atuais; trocar o nível não remove os handlers de log das tarefas em andamento.
