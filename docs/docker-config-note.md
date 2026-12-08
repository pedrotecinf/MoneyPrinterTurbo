# Nota sobre a configuração no Docker

Antes de subir pela primeira vez os serviços do Docker Compose fornecidos, copie `config.example.toml` para `config.toml` na raiz do repositório:

```bash
cp config.example.toml config.toml
docker compose -f docker-compose.release.yml up
```

Se `config.toml` já existir como arquivo comum, mantenha-o em vez de sobrescrever suas configurações. Os arquivos do Compose fornecidos montam esse arquivo do host nos containers (bind mount). Se ele não existir, o Compose pode criar uma pasta nesse caminho, o que impede o app de carregar ou inicializar a configuração.

Crie o arquivo antes de iniciar, mesmo que você pretenda informar as API keys depois pela WebUI. Quando a WebUI estiver no ar, adicione as credenciais do LLM em nuvem, dos materiais ou dos serviços de vídeo nas configurações básicas.

A criação automática a partir de `config.example.toml` pelo próprio app existe nos modos de implantação em que nenhum bind mount de arquivo ausente atrapalha a inicialização. Ela não substitui este pré-requisito na implantação com o Compose fornecido.
