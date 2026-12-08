# Servidor local de imagens para `openai_image`

Materiais de banco de vídeos muitas vezes têm pouco a ver com o roteiro. A fonte `openai_image` resolve isso gerando uma imagem por trecho do roteiro. Esta pasta tem um servidor pequeno que faz isso na sua própria GPU, sem custo por imagem.

Ele expõe a API `/v1/images/generations` da OpenAI e roda o [RealVisXL V5.0 Lightning](https://huggingface.co/SG161222/RealVisXL_V5.0_Lightning), um modelo SDXL fotorrealista que precisa de cerca de 6 passos por imagem.

Testado numa RTX 5070 Ti (16 GB):

- cerca de 3,9 s por imagem 832x1216 via HTTP depois de aquecido (uns 2 s disso são o próprio modelo)
- 5 a 7 minutos para um vídeo de 50 s com 8 cenas, incluindo voz, legendas do Whisper e renderização; a narração online responde pela maior parte da variação

## Instalação

```bash
cd docs/local-image-server
python -m venv .venv
.venv/Scripts/pip install torch --index-url https://download.pytorch.org/whl/cu128
.venv/Scripts/pip install -r requirements.txt
.venv/Scripts/python server.py
```

`uvicorn server:app --port 7861` funciona do mesmo jeito: o worker de ociosidade sobe junto com o app em qualquer um dos dois casos.

A primeira requisição baixa os pesos fp16, cerca de 6,6 GB. O servidor escuta em `http://127.0.0.1:7861`. Um `size` que não esteja no formato `WIDTHxHEIGHT` com números positivos recebe resposta 422.

Testes, a partir da raiz do repositório, sem precisar de GPU: `python -m pytest test/services/test_local_image_policy.py test/services/test_local_image_server.py`. Os testes do servidor rodam o app HTTP real com um pipeline substituto e um Ollama falso.

## config.toml

```toml
[app]
video_source = "openai_image"
openai_image_base_url = "http://127.0.0.1:7861/v1"
openai_image_model = "realvisxl-v5-lightning"
match_materials_to_script = true
video_clip_duration = 6
```

`match_materials_to_script` pede ao LLM até 8 palavras-chave na ordem da narração, o que dá uma cena por parte do roteiro. Cada imagem vira um clipe, então 8 palavras-chave x 6 s cobrem cerca de 48 s de narração. Com clipes mais curtos, as cenas se repetem para preencher o espaço.

## Compartilhando a GPU com o Ollama

Medido na RTX 5070 Ti: os pesos do SDXL ocupam 6,7 GB, e gerar uma imagem 832x1216 chega a um pico de 10,6 GB alocados. O qwen3:14b no Ollama ocupa 9,0 GB. Os dois não cabem juntos numa placa de 16 GB, então o servidor mantém só um deles na GPU por vez:

- Antes de cada imagem, ele pergunta ao Ollama quais modelos estão carregados, descarrega esses modelos e espera até o Ollama informar que saíram. Isso roda em toda requisição, não só na primeira, porque o MPT pode carregar o LLM de novo entre imagens ou entre vídeos seguidos.
- Depois de cada requisição, ele libera os buffers em cache do PyTorch. Sem isso, o processo mantém cerca de 14 GB reservados entre as imagens.
- Depois de `IMAGE_IDLE_SECONDS` (90 por padrão) sem requisição, um worker em segundo plano move o SDXL para a CPU, para o Ollama ficar com a GPU inteira no próximo roteiro.

O servidor não consegue impedir o Ollama de carregar enquanto uma imagem está sendo gerada. Rodar trabalho de LLM e de imagem no mesmo momento não é suportado: a próxima requisição de imagem recupera a GPU, mas, enquanto isso, os dois modelos dividem a placa. No Windows, o driver joga o excedente para a memória do sistema, o que é lento mas não travou nos testes. Ainda não testamos esse caso no Linux.

## Opções

| Variável | Padrão | |
|---|---|---|
| `IMAGE_MODEL` | `SG161222/RealVisXL_V5.0_Lightning` | qualquer repositório SDXL com pesos fp16 |
| `IMAGE_STEPS` | `6` | |
| `IMAGE_GUIDANCE` | `1.5` | |
| `IMAGE_IDLE_SECONDS` | `90` | tempo ocioso antes de o SDXL ir para a CPU |
| `IMAGE_IDLE_CHECK_SECONDS` | `10` | com que frequência o worker de ociosidade verifica |
| `IMAGE_PORT` | `7861` | usado pelo `python server.py` |
| `OLLAMA_URL` | `http://localhost:11434` | |
| `OLLAMA_UNLOAD_TIMEOUT` | `30` | quanto tempo esperar o Ollama liberar a GPU |
| `CONTENT_POLICY` | `policy.toml` | caminho de um arquivo de política, ou `off` |

## Política de conteúdo

As palavras-chave das cenas vêm de um LLM, então um vídeo sobre religião ou história pode pedir ao modelo de imagem coisas que não deveriam ser geradas. Antes de cada prompt chegar ao modelo, o `policy.toml` confere o conteúdo. A política vem ativada por padrão, e uma regra só age quando as palavras-chave dela aparecem.

| Regra | O que faz |
|---|---|
| `god` | Deus nunca é mostrado como figura. A cena vira luz rompendo entre as nuvens. |
| `prophet_muhammad`, `islamic_prophets`, `companions_and_family_of_the_prophet` | Sem representação, seguindo a prática islâmica. A cena vira uma paisagem vazia do lugar citado (Meca, Medina, Hira, Sinai, Jerusalém) ou, se não houver lugar, um deserto ao nascer do sol. |
| `bahai_central_figures`, `sikh_gurus` | Sem representação. A cena vira um lugar adequado, sem pessoas. |
| `atrocities` | Sem "fotos históricas" fabricadas de atrocidades reais. A cena vira um memorial com velas. |
| `children_in_distress` | A cena vira uma imagem simbólica sem pessoas. |
| `living_public_figures` | Sem rostos fotorrealistas de ocupantes de cargos citados pelo nome. A cena vira um prédio do governo. |
| `sacred_script` | Modelos de imagem escrevem árabe, hebraico, sânscrito ou gurmukhi falsos, então a caligrafia vira padrões geométricos. |
| `holy_books` | Livros sagrados aparecem fechados e sem letras. |
| `revered_figures` | Jesus, Maria, o Buda, divindades hindus e outros são representados nessas tradições, então são mantidos, com enquadramento respeitoso. |

`islamic_prophets_english_names` vem desativada por padrão. Para conteúdo islâmico, ative-a para que Jesus, Moisés, Abraão e Noé também sejam mostrados como lugares em vez de pessoas.

Trocar a cena inteira é proposital. Só um prompt negativo não mantém as pessoas fora com segurança: nos testes, ele ainda gerou figuras em 2 de 6 cenas de profetas. Aumentar a força de guidance para compensar estragou as imagens do modelo Lightning.

Limites conhecidos: regras por palavra-chave deixam passar formulações que não estão na lista e podem disparar errado com nomes comuns (Muhammad Ali, uma pessoa chamada Isa). `test/services/test_local_image_policy.py` cobre os casos esperados. Edite o `policy.toml` para adequá-lo ao seu público.
