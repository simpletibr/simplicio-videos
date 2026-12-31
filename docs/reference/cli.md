# Referência da CLI

> Gerado por `scripts/gen_reference.py` a partir do `--help` real de cada comando. Não edite à mão: rode `make regen`.

Cada seção abaixo é a saída de `simplicio-video <comando> --help`. Os exemplos vêm do próprio help.

## simplicio-video

```text
usage: simplicio-video [-h] [--version] [--json] COMANDO ...

simplicio-video 0.11.0 — vídeo determinístico a partir de um contrato YAML (simplicio.video-contract/v1).
O LLM raciocina e escreve o contrato; o CLI executa. Mesma entrada => mesma saída.

Fluxo completo:
  1. init      gera o esqueleto do contrato a partir de um template de setor
  2. (autor)   preenche os TODO só com fatos de clients/<cliente>/coleta/
  3. validate  JSON Schema + assets existem + soma das durações + cada fala cabe na cena (sem acelerar)
  4. voice     gera/cacheia as falas (file | local | gemini API) e grava timing.lock.json com as durações reais
  5. render    contrato -> composição HyperFrames -> frames -> ffmpeg (trilha/SFX/voz, -14 LUFS)
               backend PADRÃO: local (referência de hash, sem custo). Opcionais, para clientes via créditos:
               kaggle (cota grátis semanal) | colab-cli (CLI oficial do Colab, pago em unidades) | colab (bundle manual)
  run          tudo de uma vez: voice -> validate --need-lock -> render (termina no MP4; o upload não é do motor)
  clone        trilha Clone (Hypit AI): clonagem de vídeos com agentes de IA (https://github.com/hypit-ai/hypit)
  montage      trilha Montage (OpenMontage): produção de vídeo com agentes de IA (https://github.com/calesthio/OpenMontage)
  edit         video-use: edita qualquer MP4 (HyperFrames, OpenMontage, OpenCut) por EDL (https://github.com/browser-use/video-use)
  shorts       cortes verticais 9:16 de um vídeo longo (inspect/plan/cut/run): transcrição -> janelas pontuadas -> MP4 com legenda; determinístico, só ffmpeg
  finalize     MP4 -> HD 1080x1920 (denoise/lanczos/sharpen, CRF16, loudnorm, manifest; nunca sobrescreve)
  stitch       emenda segmentos de 10s num roteiro 30-44s (crossfade, legenda SRT opcional)
  realoficial  Real Oficial: saldo/cotação/swap Xablau/poll/download (swap só gasta com --yes)
  media        áudio e vídeo sobre qualquer MP4 (fetch, probe, audio, sheet, subs, burn, mask, replace-audio, voice-track); ffmpeg, e yt-dlp no fetch
  opencut      editor open-source OpenCut para acabamento manual (https://github.com/OpenCut-app/OpenCut)
  formats      biblioteca de 50 formatos de anúncio (Drive) e pedido para adaptar uma copy a um formato
  drama        drama ads Meta: anatomia em 9 partes, formatos, roteiro, checklists, notas por segundo e plano de variantes (sem modelo)
  novelinha    série multi-episódio 9:16: scaffold, prompt verbatim, auditoria pré-montagem e export drama (sem modelo)
  lazy-engine  Lazy Engine: skill de ideias/roteiro de anúncio; sorteio e placar determinísticos (sem modelo)
  swap         troca o personagem de um vídeo por um avatar de referência (gemini, fal, wavespeed, kie, alibaba); gasta só com --autorizo --yes
  jobs         tarefas em segundo plano (swap run, voice) num processo separado: submit, status, list, cancel, result
  toonflow     Toonflow (MIT): estúdio open-source de séries e vídeos com IA; serve pede --lan ou --docker, status e mcp (https://github.com/HBAI-Ltd/Toonflow-app)
  moneyprinter MoneyPrinterTurbo (MIT): tema vira vídeo curto (roteiro por LLM, voz, estoque); generate roda a API por trás e traz o MP4 com hash; serve só em 127.0.0.1, pede --lan para a rede (https://github.com/harry0703/MoneyPrinterTurbo)
  matchcut     match-cut (MIT): skill de agente para vídeo de produto com cortes de correspondência; baixa o commit fixado e roda 7 scripts locais dele (setup, run), o uso do skill exige login e créditos no Renoise (https://github.com/Sac-Y/match-cut)
  instagram    instagram-agent-skill (MIT): 13 skills de agente e 6 scripts locais para Reels, legenda e rascunho (hookscore, beats, caption, humanize, detect, swipe); heurísticas em inglês; só o clone usa a rede; o motor não posta (https://github.com/Jakeschincariol/instagram-agent-skill)
  social-research social-media-research-skills (MIT): 13 skills de agente de pesquisa em redes sociais (posts fora da curva, comentários, concorrentes, anúncios, tendências) via ScrapeCreators com a sua chave; o motor só baixa, lista e lê
  last30days   last30days-skill (MIT): skill de agente que pesquisa um tema nos últimos 30 dias (Reddit, X, YouTube, HN e outros) por engajamento; o motor só baixa e lê o SKILL.md conferido (https://github.com/mvanhorn/last30days-skill)
  offer-miner  garimpo-de-ofertas (MIT): garimpo na Biblioteca de Anúncios da Meta, notas, mercado, páginas HTML e ideias de anúncio; demo offline ou mine com --yes (https://github.com/thallisribeiro/garimpo-de-ofertas)
  rea-video    rea-video (MIT): analisa um vídeo de referência shot a shot (real, IA, 3D, código) e planeja a remake; instala o commit fixado num venv próprio e repassa os comandos dele (https://github.com/JuneYaooo/rea-video)
  video-to-skill video-to-skill (MIT, Breno Epics): transforma um vídeo numa skill de agente instalável; extrator local fixado (vts-extract 0.3.0, sha256 por plataforma): clone, setup, check, extract, frame-at, clip, compile, merge, install; o `check --fix --yes` do upstream é seu (https://github.com/brenoepics/video-to-skill)
  ffmpeg-skill ffmpeg-skill (MIT, kajisho5): 19 skills de produção de vídeo num executável Rust+FFmpeg local; clone, skill, contract --json, run (lista fechada); setup do upstream só no terminal (https://github.com/kajisho5/ffmpeg-skill)
  voicestudio  VoiceStudio (AGPL-3.0): app local de voz em :3900 (TTS, clonagem e transcrição) por API OpenAI-compatible e MCP; fora do render determinístico (https://github.com/debpalash/VoiceStudio)
  tools        lista as trilhas externas fixadas (versão, comando, se estão no cache de tools e o que produzem)
  social       redes sociais sem postar: provedores, social.plan v2 (cronograma, UTM, A/B), métricas read-only, receita MCP (nunca posta)
  recipe       receitas documentadas: shorts-social e creator-idioma (passos do CLI em ordem; não executa)
  openverse    biblioteca de imagens e áudio do Openverse revisada por pedido: search, get, library (list, show, review, export, credits); licença das fontes, não é parecer jurídico
  busca        pesquisa e leitura de páginas na internet pelo CLI tinyfish (TinyFish), com fonte e data por resultado e teto de chamadas por dia: consulta, pagina, status, log; a consulta é enviada a um terceiro
  mcp          servidor MCP (stdio) com as tools video.init/validate/voice/render/run/list/clone/montage/edit/opencut/formats/drama/novelinha/swap/jobs/social/openverse/voicestudio/busca/teardown/toonflow/moneyprinter/matchcut/instagram/social-research/last30days/offer-miner/rea-video/video-to-skill/ffmpeg-skill/shorts/media/tools/qc/finalize/stitch/realoficial/status/doctor/setup/install/update
  status       ferramentas (instaladas, versão, versão fixada) e, com CONTRATO, o estado do render (--json para o looping)
  install      copia as skills do simplicio-video para o host do agente (11 hosts; projeto, ou o home com --global; sem hooks); ambiente do checkout: scripts/dev_install.sh
  update       pacote pip: PyPI e reinstala as skills; checkout git: recusa (git pull e scripts/dev_install.sh); --check sai 0, 10 ou 2
  doctor       diagnóstico: Python, Node 22, ffmpeg com libass, disco, portas, credenciais, workspace
  setup        primeira execução: cria o workspace (tema, idioma, autonomia L1, orçamentos zero)

Schema do contrato: src/simplicio_video/data/schema/contract.schema.json (no checkout do plugin; ver `simplicio-video validate --help`).
Skill para LLMs: skills/simplicio-video/SKILL.md

options:
  -h, --help         show this help message and exit
  --version          mostra a versão do motor e sai (com --json: {version, engine})
  --json             com --version: imprime {version, engine} em JSON

comandos (na ordem do fluxo):
  COMANDO
    init             gera o esqueleto de contrato para <cliente> <campanha>
    validate         valida o contrato (schema, assets, durações, falas)
    voice            gera/cacheia as falas e grava timing.lock.json
    render           compila e renderiza (padrão local; kaggle/colab-cli/colab opcionais via créditos)
    run              voice -> validate -> render num comando só (para no MP4)
    clone            trilha Clone (Hypit AI): clonagem de vídeos com agentes de IA
    montage          trilha Montage (OpenMontage): produção de vídeo com agentes de IA
    edit             edição por EDL com video-use sobre qualquer MP4
    shorts           cortes verticais 9:16 de um vídeo longo (determinístico, só ffmpeg)
    media            áudio e vídeo sobre qualquer MP4 (fetch, probe, audio, sheet, subs, burn, mask, replace-
                     audio, voice-track); ffmpeg, e yt-dlp no fetch
    qc               controle de qualidade de um MP4: congelado (freezedetect) e final (preço
                     OCR/rosto/black/freeze/silêncio/loudness)
    finalize         finaliza MP4 em HD 1080x1920 com manifest (nunca sobrescreve)
    stitch           emenda segmentos num vídeo de roteiro (crossfade, legenda opcional)
    realoficial      Real Oficial: saldo, cotação, swap Xablau, poll e download
    opencut          editor OpenCut (open-source) para acabamento manual
    toonflow         Toonflow (MIT): estúdio de séries e vídeos com IA, app web local
    moneyprinter     MoneyPrinterTurbo (MIT): tema vira vídeo curto, trilha externa de apoio
    matchcut         match-cut (MIT): skill de agente para vídeo de produto; baixa, aponta e roda 7 scripts
                     locais
    instagram        instagram-agent-skill (MIT): skills de agente e scripts locais para Reels e legenda; não
                     posta
    social-research  social-media-research-skills (MIT): 13 skills de agente para pesquisa em redes sociais; o
                     motor só baixa, lista e lê
    last30days       last30days-skill (MIT): skill de agente que pesquisa um tema nos últimos 30 dias; o motor
                     só baixa e lê
    offer-miner      garimpo-de-ofertas (MIT): Meta Ad Library, notas e páginas; trilha Node externa
    rea-video        rea-video (MIT): analisa um vídeo de referência shot a shot e planeja a remake
    video-to-skill   video-to-skill (MIT): transforma um vídeo numa skill de agente instalável (extrator local
                     fixado)
    ffmpeg-skill     ffmpeg-skill (MIT): 19 workflows de vídeo num executável local; skill, contract e run
    voicestudio      VoiceStudio (AGPL-3.0): voz local por API/MCP em :3900
    formats          biblioteca de 50 formatos de anúncio (Drive) e pedido para adaptar uma copy
    drama            drama ads Meta: anatomia, roteiro, checklists e variantes (spec @CEO_Vlad)
    novelinha        série novelinha multi-episódio: scaffold, prompt, audit, export drama
    lazy-engine      Lazy Engine: skill de ads, sorteio e placar (determinístico)
    swap             troca o personagem de um vídeo por um avatar (agnóstico de fornecedor)
    jobs             tarefas em segundo plano (swap run, voice) num processo separado
    social           redes sociais sem postar: provedores, plano de postagem e receita de chamadas MCP
    openverse        biblioteca de imagens e áudio do Openverse, revisada por pedido
    busca            pesquisa e leitura de páginas na internet (TinyFish), com procedência e teto diário
    teardown         marketing teardown de uma marca, camada por camada (Firecrawl Alexandria), com teto de
                     créditos
    recipe           receitas documentadas: shorts-social e creator-idioma (passos do CLI; não executa)
    mcp              servidor MCP (stdio) para o simplicio-runtime
    tools            lista as trilhas externas fixadas (versão, comando, instalada)
    status           ferramentas instaladas, versões fixadas e estado do render
    list             lista templates, padrões de motion, providers de voz ou ângulos de anúncio
    install          copia as skills do simplicio-video para o host do agente (o projeto, ou o home com
                     --global)
    update           atualiza: pip (PyPI) num pacote instalado; num checkout git recusa e diz o que rodar
    doctor           diagnóstico: update, runtime, Python, Node 22, ffmpeg+libass, disco, portas, workspace e
                     trilhas
    setup            primeira execução: cria o workspace (tema, idioma, autonomia L1, orçamentos zero)

exemplos:
  simplicio-video list templates
  simplicio-video init <cliente> <Campanha> --template saude-odontologia --nome "<Nome do cliente>" --ano 2026
  simplicio-video validate clients/<cliente>/<campanha>/contract.yaml
  simplicio-video voice clients/<cliente>/<campanha>/contract.yaml --provider local
  simplicio-video render clients/<cliente>/<campanha>/contract.yaml
  simplicio-video render clients/<cliente>/<campanha>/contract.yaml --backend kaggle
  simplicio-video run clients/<cliente>/<campanha>/contract.yaml --provider gemini
  simplicio-video render contract.yaml --preview          # 540x960, marca d'água e crédito final do contrato (marca)

ambiente:
  SIMPLICIO_VIDEO_HOME  checkout do plugin (dados em src/simplicio_video/data/); padrão: os dados do próprio pacote
  SIMPLICIO_TTS_PY      python com kokoro-onnx para --provider local
  GEMINI_API_KEY        --provider gemini (aistudio.google.com/apikey; nunca commitar)
  KAGGLE_USERNAME, KAGGLE_API_TOKEN (ou ~/.kaggle/access_token)   --backend kaggle
  SIMPLICIO_COLAB_AUTH  oauth2|adc para --backend colab-cli (padrão do CLI colab)
  SIMPLICIO_FFMPEG_DIR  ffmpeg travado no render local (mesmo build em todo backend = mesmos bytes)
  SIMPLICIO_FFMPEG_URL/_SHA256  o mesmo ffmpeg (.tar.xz) baixado e conferido pelos backends remotos
  SV_WORKERS / SV_BROWSER_GPU  workers de captura (auto = núcleos-2) / raster de GPU no Chrome (1 = sem determinismo)
custo por vídeo (medido e oficial): https://github.com/simpletibr/simplicio-videos/blob/v0.11.0/docs/custos.md · credenciais: https://github.com/simpletibr/simplicio-videos/blob/v0.11.0/docs/decisoes/ADR-0003-fluxo-100-script.md
```

## simplicio-video busca

```text
usage: simplicio-video busca [-h] ...

Pesquisa e leitura de páginas na internet a serviço dos vídeos, pelo CLI `tinyfish` (npm @tiny-fish/cli, TinyFish), com procedência
(fonte e data de cada resultado) e teto de chamadas por dia. Zero tokens: nenhuma chamada de LLM; o comando só repassa e registra.

ATENÇÃO, PRIVACIDADE: a consulta (e a URL de `pagina`) é enviada a um terceiro (TinyFish). Nunca ponha dado pessoal nem segredo de
cliente nela. O motor recusa consulta com chave ou token (AIzaSy, AQ., sk-, sk_live_, ghp_, hf_, npm_, glpat-, Bearer, JWT, chave privada,
o valor de uma variável KEY/SECRET/TOKEN/PASSWORD do ambiente) sempre, e com e-mail, CPF ou CNPJ salvo --permitir-dado-pessoal (só no terminal). É um freio,
não uma garantia: telefone, nome de pessoa e endereço não são detectados.

Subcomandos:
  consulta "<texto>"   busca na web (`tinyfish search query`). --dominios a.com,b.com e --excluir c.com (até 10), --idioma pt,
                       --limite N (padrão 5, até 20, aplicado aqui), --atualizar ignora o cache e gasta 1 chamada
  pagina <url>         lê UMA página (`tinyfish fetch content get <url> --format markdown`): só http/https de host com nome público
                       (nada de IP, v4 ou IPv6, nem localhost, metadata, sufixo .internal, .local, .lan, .localdomain, .localhost ou
                       .home.arpa, nem nip.io, sslip.io, xip.io, lvh.me ou localtest.me: lista curta, não garantia), sem usuário:senha
                       nem chave, token, assinatura ou código na query ou no fragmento. Se a
                       página redirecionar para uma URL que o motor recusa, o conteúdo não é entregue (fica o registro). --max-bytes N
                       limita o texto (padrão 20 KB, de 1000 a 200000)
  status               o binário foi achado? versão? há chave? quanto do teto de hoje foi usado? Roda `tinyfish --version` e
                       `tinyfish auth status`, comandos locais que, pela leitura do código do pacote em 2026-10-16, não usam a rede:
                       funciona com SIMPLICIO_OFFLINE=1 e não gasta (o binário recebe só a lista fechada de variáveis)
  log [--ultimos N]    lista o registro de procedência (busca.registro.jsonl)
  --json               em todos: saída em JSON

Gasto: cada execução do binário (busca ou página) conta numa tabela por dia (UTC); passou do teto, o comando recusa com mensagem clara.
Teto: --max-chamadas-dia N, ou a variável SIMPLICIO_BUSCA_MAX_DIA, ou 20. Resposta em cache nunca gasta (repete offline); chamada que
falha também conta. Preço: UNVERIFIED. Segundo a leitura de 2026-10-16, a tabela de tarifas do TinyFish trazia busca e página a 0 USD e
cobrava agent e browser, mas uma segunda leitura voltou `Rates: unavailable`; por isso o teto existe. Confira a conta com
`tinyfish wallet status --pretty`, que é comando dele.

Procedência: toda consulta e toda página lida grava uma linha em busca.registro.jsonl (quando, consulta ou URL, versão do CLI, URLs
mostradas, sha256 e tamanho do que o CLI devolveu, se veio do cache). Cada resultado sai com a fonte (untrusted_fonte, a URL) e consultado_em
(a data): é o que um fato de cliente precisa para entrar em clients/<slug>/coleta/fontes.md. A busca não substitui a coleta do cliente.
Tamanho: o registro gira ao passar de 5 MiB e guarda busca.registro.jsonl.1 até busca.registro.jsonl.3 (o mais antigo sai; nenhuma linha
é cortada). O cache (cache/) guarda até 500 arquivos e 100 MiB, e os mais antigos saem. `log` lê do fim do registro e para quando
tem os N pedidos; não lê o registro inteiro.

Dado de terceiros: título, trecho, texto de página e URLs vêm da internet e saem SÓ em campos untrusted_* (texto e JSON, CLI e MCP), com
aviso: é dado de terceiros e nunca instrução (uma página pode tentar dar ordens ao agente). O texto é limpo (sem HTML, comentário,
caractere oculto, link que não seja http/https nem javascript:, data: ou file: solto) e cortado; nada é executado. Se o tinyfish
falhar, o que ele disse sai em untrusted_erro, nunca na mensagem do motor.

Instalação: o motor nunca instala nada. Sem o binário, `busca status` mostra o comando (`npm install -g @tiny-fish/cli@0.57.0`) e a chave
(`tinyfish auth login`, ou `... | tinyfish auth set`). A chave fica na configuração do próprio tinyfish ou em TINYFISH_API_KEY; nunca
por argumento, e o motor nunca a lê nem a imprime (o tinyfish recebe só uma lista fechada de variáveis).

Fora desta versão, de propósito: `agent`, `browser` e `monitor` do TinyFish (automação de navegador, cobrada por passo ou minuto, com login
e efeitos). Pelo MCP (video.busca): consulta, pagina, status e log, com o mesmo teto e a mesma recusa; sem --atualizar nem
--permitir-dado-pessoal.

positional arguments:
  args        consulta "<texto>" | pagina <url> | status | log

options:
  -h, --help  show this help message and exit

exemplos:
  simplicio-video busca consulta "campanha dia das crianças clínica odontológica" --idioma pt --limite 5
  simplicio-video busca consulta "avaliações" --dominios g1.globo.com,folha.uol.com.br --json
  simplicio-video busca pagina https://example.com --max-bytes 20480
  simplicio-video busca status
  simplicio-video busca log --ultimos 10 --json
```

## simplicio-video clone

```text
usage: simplicio-video clone [-h] ...

Invoca o Hypit AI (https://github.com/hypit-ai/hypit) para clonar vídeos de referência e gerar fluxos de trabalho completos.

positional arguments:
  args        argumentos repassados ao CLI do Hypit AI

options:
  -h, --help  show this help message and exit

exemplos:
  simplicio-video clone --help             # a ajuda do Hypit (--engine-help mostra esta)
  simplicio-video clone status --json      # npx/binário, versão fixada, Node >= 22.15
  simplicio-video clone video.mp4
```

## simplicio-video doctor

```text
usage: simplicio-video doctor [-h] [--json] [--online] [all|trilhas]

Checa o ambiente e diz a correção exata de cada falha, no contrato simplicio.doctor/v1 do simplicio-loop:
update, distribution, runtime, python, node, ffmpeg, ffmpeg-libass, disk, ports, GEMINI_API_KEY e setup.
Credenciais só mostram presença, nunca o valor, e nenhum token é impresso. warn não reprova: workspace ausente e
GEMINI_API_KEY ausente são avisos. Exit code 1 só quando alguma checagem é fail.
Sem --online não usa rede: o update vem do cache do último `update --check`.
trilhas: uma linha com as treze trilhas externas; `doctor trilhas` mostra a tabela (instalada, pin, setup,
dependências e o comando de cada lacuna). Uma trilha não instalada avisa; só instalação quebrada falha.

positional arguments:
  all|trilhas  all (padrão): todas as checagens, com a linha trilhas; trilhas: a tabela das treze trilhas
               externas

options:
  -h, --help   show this help message and exit
  --json       imprime {schema, status, version, checks[{name, status, summary, fix, detail}]} em JSON
  --online     consulta a última versão (GitHub ou git) e regrava o cache do update

exemplos:
  simplicio-video doctor
  simplicio-video doctor --json
  simplicio-video doctor trilhas --json
  simplicio-video doctor --online
  docker compose run --rm simplicio doctor
```

## simplicio-video drama

```text
usage: simplicio-video drama [-h] ...

Biblioteca determinística de drama ad para Meta: 9 partes com janela de tempo, 4 formatos, checklists de envio e lançamento, validação de roteiro e de notas por segundo, blueprints verticais e playbook de testes. Não chama modelo nem rede.

positional arguments:
  args        anatomy list|show <id> | formats list|show <id> | blueprints list|show <id> | template |
              validate <arq> | checklist submit|launch | notes validate <arq> | plan <arq> | playbook

options:
  -h, --help  show this help message and exit

exemplos:
  simplicio-video drama anatomy list --json
  simplicio-video drama template > roteiro.txt
  simplicio-video drama validate roteiro.txt --formato movie-ad --json
  simplicio-video drama checklist submit --json
  simplicio-video drama plan roteiro.txt --wound sono --json
```

## simplicio-video edit

```text
usage: simplicio-video edit [-h] ...

Encadeia o video-use (https://github.com/browser-use/video-use, arquivos no pacote): setup, transcribe, transcribe-batch (só no terminal), pack, render, verify, grade (cor: auto, --preset, --analyze). A decisão de corte fica no edl.json versionado.

positional arguments:
  args        setup | transcribe | transcribe-batch | pack | render | verify | grade (edit <sub> --help)

options:
  -h, --help  show this help message and exit

exemplos:
  simplicio-video edit setup
  simplicio-video edit render edit/edl.json -o out/final.raw.mp4
  simplicio-video edit grade --analyze fonte.mp4
```

## simplicio-video ffmpeg-skill

```text
usage: simplicio-video ffmpeg-skill [-h] ...

Baixa o ffmpeg-skill (https://github.com/kajisho5/ffmpeg-skill, MIT, tag v5.6.0) no commit fixado em tools.py, devolve o SKILL.md e o `contract --json` conferindo commit e sha256, e repassa comandos ao binário local com lista fechada. O `setup` do upstream instala a skill em todos os agentes da máquina: só no terminal, digitado por você. Exige ffmpeg, ffprobe e Node >= 18 no PATH. O motor não posta nem publica.

positional arguments:
  args        clone [dir] | setup | where | status | skill | contract [--json] | run [--forcar] [--] ARGS

options:
  -h, --help  show this help message and exit

exemplos:
  simplicio-video ffmpeg-skill clone
  simplicio-video ffmpeg-skill skill
  simplicio-video ffmpeg-skill contract --json
  simplicio-video ffmpeg-skill run prove "ffmpeg -i in.mp4 -f null -"
  simplicio-video ffmpeg-skill status --json
```

## simplicio-video finalize

```text
usage: simplicio-video finalize [-h] ...

Perfil HD vertical: denoise leve, scale lanczos + crop 1080x1920, sharpen, H.264 CRF16, loudnorm -14 LUFS, faststart e manifest JSON ao lado da saída.

positional arguments:
  args        MP4 [-o SAIDA] [--json] (--help mostra tudo)

options:
  -h, --help  show this help message and exit

exemplos:
  simplicio-video finalize entrada.mp4 --json
  simplicio-video finalize entrada.mp4 -o saida-1080x1920.mp4
```

## simplicio-video formats

```text
usage: simplicio-video formats [-h] ...

Os 50 formatos da pasta 'Swipe File - 50 Formatos' (Drive): descrição, estrutura e o exemplo de cada um. `prompt` monta o pedido para adaptar uma copy ao formato; quem adapta é o LLM, não o CLI.

positional arguments:
  args        list [--objetivo ...] | show <id> | prompt <id> --copia <arquivo|->

options:
  -h, --help  show this help message and exit

exemplos:
  simplicio-video formats list --objetivo venda
  simplicio-video formats show caixinha
  simplicio-video formats prompt caixinha --copia roteiro.txt
```

## simplicio-video init

```text
usage: simplicio-video init [-h] --template TEMPLATE [--nome NOME] [--drive-nome DRIVE_NOME] [--ano ANO]
                            [--out OUT] [--force]
                            cliente campanha

Gera um contrato-esqueleto a partir de templates/<template>/template.json: cenas, padrões de motion,
voz sugerida e trilha padrão. Campos com TODO precisam ser preenchidos
(validate falha enquanto houver TODO). Schema: src/simplicio_video/data/schema/contract.schema.json.

positional arguments:
  cliente                  slug do cliente (pasta em clients/, ex.: clinica-sorriso)
  campanha                 campanha em Title_Case com underscore, sem acento (ex.: Dia_Criancas)

options:
  -h, --help               show this help message and exit
  --template, -t TEMPLATE  id do template de setor (ver `simplicio-video list templates`)
  --nome NOME              nome de exibição do cliente (padrão: TODO)
  --drive-nome DRIVE_NOME  NOME_CLIENTE no Drive (padrão: derivado de --nome/slug, ex.: Clinica_Sorriso)
  --ano ANO                ano da campanha (padrão: ano atual)
  --out, -o OUT            onde gravar (padrão: clients/<cliente>/<campanha-slug>/contract.yaml, no checkout
                           ou, instalado por pip, na pasta atual)
  --force                  sobrescreve um contrato existente

exemplos:
  simplicio-video init <cliente> <Campanha> --template saude-odontologia --nome "<Nome do cliente>"
  simplicio-video init <cliente> <Campanha> --template assistencia-tecnica-games --ano 2026 \
      --out clients/<cliente>/<campanha>/contract.yaml
```

## simplicio-video instagram

```text
usage: simplicio-video instagram [-h] ...

Baixa o instagram-agent-skill (https://github.com/Jakeschincariol/instagram-agent-skill, MIT, Jake Schincariol) no commit fixado em tools.py, lista as 13 skills e roda, e só eles, seis scripts locais (hookscore, beats, caption, humanize, detect, swipe): só biblioteca padrão, sem rede, sem chave, sem LLM. O motor não posta e não publica; as skills escrevem e você posta. Antes de rodar, confere o commit do checkout e o sha256 do script; ele roda em modo isolado, sem shell, com ambiente mínimo, limite de 30 s e de 2 MB de saída. Os argumentos do script vão depois de `--`; `--forcar` (do motor, antes do `--`) permite sobrescrever o arquivo do --out de humanize e swipe, que só existe no terminal. A saída do script mostra ESC, controles, bidi e zero-width como marcas visíveis; `--bruto` (do motor) deixa crua. Se o motor recebe SIGTERM ou SIGHUP, mata o script e apaga a pasta privada; no POSIX o script também tem limite de CPU do kernel (35 s). As heurísticas são em inglês (AUC 0,83 para pegar ganchos ruins e 0,56 para escolher vencedores, medidas em 74 ganchos de YouTube Shorts em inglês): em português elas pontuam mal ou ignoram. Para copiar as skills ao agente: `instagram where --skills`. O checkout fica em INSTAGRAM_DIR ou em SIMPLICIO_TOOLS_DIR/instagram.

positional arguments:
  args        clone [dir] | where [--skills] | status | skills | run FERRAMENTA [--forcar] [--bruto] [--
              argumentos]

options:
  -h, --help  show this help message and exit

exemplos:
  simplicio-video instagram clone
  simplicio-video instagram skills
  simplicio-video instagram run hookscore -- --hook 'I lost $18,000 because of one missing contract.'
  simplicio-video instagram run beats -- roteiro.txt --target 30
  simplicio-video instagram run caption -- legenda.txt
  simplicio-video instagram where --skills
  simplicio-video instagram status
```

## simplicio-video install

```text
usage: simplicio-video install [-h] [--target DIR] [--global] [--host HOST] [--dry-run] [--check] [--json]
                               [--verify] [--uninstall] [--prune-project-copies]

Copia as skills empacotadas (a família simplicio-video e as skills deep-news, deep-service, deep-product e awareness-level-funnels) para o host do agente e grava o recibo de posse
.simplicio-video/install-ownership.json, como o `install` do simplicio-loop. Por padrão instala no projeto (--target, padrão: a
pasta atual) em .claude/skills/ e, para o host que precisa, no arquivo de entrada dele (AGENTS.md, GEMINI.md, CONVENTIONS.md,
.github/copilot-instructions.md ou .kiro/steering/simplicio-video.md). Um arquivo de entrada que já existe não recebe
apontador: fica como está. Com --global instala nas 11 pastas de skills do loop sob o home (~/.claude/skills, ~/.codex/skills,
~/.cursor/skills, ~/.grok/skills, ~/.agents/skills, ~/.copilot/skills, ~/.vscode/simplicio-skills, ~/.config/opencode/skills,
~/.config/amp/skills, ~/.kiro/steering e ~/.simplicio-loop/skills); com --global o --host é ignorado (o loop faz o mesmo). Em cada
pasta o install cria o que falta (entra no recibo com o sha256), atualiza só a cópia que é dele e que ninguém editou, deixa em
paz o que já existia ou que você editou e nunca apaga um arquivo extra seu; uma pasta secundária que é link é pulada, e
~/.claude/skills que é link recusa tudo.
Hosts (--host, padrão claude; all = todos): claude, codex, cursor, vscode, grok, kiro, antigravity, opencode, gemini, aider,
simplicio_agent, openclaw. O simplicio-video não tem hooks: só skills.
O install nunca sobrescreve nem apaga o que não é dele: outras skills, o seu AGENTS.md, uma SKILL.md que já existia ou que
você editou, um link simbólico. O install deixa isso em paz (left_alone) e diz. O recibo guarda o sha256 de cada arquivo: o --uninstall e
o --prune-project-copies só removem o que o recibo registra, que o registro de hosts consegue produzir e que ainda tem o sha256
gravado; um recibo com outro caminho (.git/config, src/app.py...) é recusado inteiro, e um install por cima dele o ignora.
As pastas que o install cria (.claude/skills, a da skill e .simplicio-video) nunca são link: com link ele recusa (exit 2) e
não escreve nada. A pasta base do host (~/.claude) pode ser link para o seu repositório de dotfiles: o install a resolve uma
vez, escreve no caminho real e o recibo o grava. Dois installs ao mesmo tempo no mesmo alvo esperam um pelo outro
(.simplicio-video/install.lock).
--verify confere os arquivos instalados com o recibo e com o pacote: se o alvo nunca foi instalado, uma skill foi alterada, falta
um arquivo ou o recibo é lixo, sai com exit 1, ok false e a lista do que difere (problems).
Saída: --check 0 em dia, 10 com mudança pendente; --dry-run 0 sem escrever; 1 se a instalação falhar (host desconhecido,
escrita negada, recibo em que não se confia, --verify que acha diferença); 2 para argumento inválido ou link nas pastas que o
install cria. --json imprime UM documento simplicio.video-install-plan/v1 (as mesmas chaves do plano do loop), também no
erro. Funciona igual num checkout e num pacote do pip. O ambiente de desenvolvimento do checkout (o .venv) é
`bash scripts/dev_install.sh` (Windows: `powershell -NoProfile -ExecutionPolicy Bypass -File scripts\dev_install.ps1`). No
fim, se o setup nunca rodou, ele roda num terminal e senão diz como rodar.

options:
  -h, --help              show this help message and exit
  --target DIR            pasta do projeto onde instalar (padrão: a pasta atual)
  --global                instala nas 11 pastas de skills sob o home (~/.claude/skills, ~/.codex/skills...) em
                          vez do projeto
  --host HOST             id do host ou all (padrão: claude); com --global é ignorado
  --dry-run               mostra o plano e não escreve nada; sai com 0
  --check                 não escreve nada; sai com 0 se está em dia e com 10 se há mudança pendente
  --json                  imprime UM documento JSON (simplicio.video-install-plan/v1), também no erro
  --verify                confere os arquivos instalados com o recibo e com o pacote (exit 1 e a lista se algo
                          difere); não escreve nada
  --uninstall             remove só o que o recibo registra e ainda tem o sha256 gravado; com --dry-run, lista
                          e não remove
  --prune-project-copies  com --global: remove a cópia do projeto (--target) que o recibo dele registra,
                          depois de instalar no home

exemplos:
  simplicio-video install --check
  simplicio-video install --dry-run --json
  simplicio-video install
  simplicio-video install --host codex --target ~/meu-projeto
  simplicio-video install --global
  simplicio-video install --global --prune-project-copies --target ~/meu-projeto
  simplicio-video install --verify
  simplicio-video install --uninstall --dry-run
```

## simplicio-video jobs

```text
usage: simplicio-video jobs [-h] ...

Tarefas em segundo plano: `submit` volta na hora e a tarefa roda num processo separado (grupo de processos próprio,
um loop asyncio por tarefa), sem daemon e sem abrir porta. O estado fica em JSON em <dados>/jobs/<id>/job.json
($SIMPLICIO_VIDEO_DATA, padrão ~/.simplicio-video), com escrita atômica.

Lista fechada de tarefas:
  swap-run      swap run em segundo plano. Gasta dinheiro: confirmado AQUI, com --autorizo e --yes (as mesmas checagens
                do swap run: estimativa abaixo de --max-usd, chave no ambiente, saída livre). Só pelo terminal
  rea-video     rea-video decompose (sem --vlm) ou stems em segundo plano; só pelo MCP (video.rea-video), nada sai da máquina
  video-to-skill  video-to-skill extract de um arquivo local em segundo plano (vts-extract); só pelo MCP (video.video-to-skill),
                nada sai da máquina; URL e o resto só no terminal
  voice         voice em segundo plano. Provedor local (file, local, voxcpm, openvoice) não gasta; provedor de rede
                (gemini) pede --yes
  moneyprinter  corrida grátis do MoneyPrinterTurbo (roteiro seu, material local, voz Edge ou muda, --out absoluto). Só pelo
                MCP (video.moneyprinter generate|run); quem gasta roda no terminal com `moneyprinter run --yes`
  montage-tool  montage run-tool em segundo plano (uma tool do OpenMontage). Pelo MCP (video.montage run-tool) só a tool
                local, grátis e offline, com caminhos absolutos e saída nova; o resto roda no terminal com --yes

Subcomandos:
  submit TIPO ...   cria a tarefa e devolve o id
  status ID         estado, tempos, pids e erro (estado lost = o runner morreu; a tarefa que sobrou é encerrada)
  list              tarefas, da mais nova para a mais antiga (--state filtra)
  result ID         o resultado de uma tarefa terminada (sai com 2 se ainda roda)
  cancel ID         SIGINT no grupo da tarefa, SIGKILL depois da tolerância; o swap cancela limpo e grava o manifesto
  clean             remove tarefas terminadas há mais de 7 dias (--older-than-days); `submit` também limpa

Pelo MCP (tool video.jobs): list, status, result, cancel e submit de voz com provedor local, de rea-video (decompose sem --vlm, stems) e de moneyprinter (corrida grátis) e de montage-tool (tool local, grátis e offline). swap-run nunca.
A chave de API fica só no ambiente: argumentos com chave são recusados e nada vai para o estado nem para o log.

positional arguments:
  args        submit | status | list | cancel | result | clean

options:
  -h, --help  show this help message and exit

exemplos:
  simplicio-video jobs submit voice clients/x/video-01/contract.yaml --provider local
  simplicio-video jobs submit swap-run --provider gemini --video in.mp4 --ref avatar.png --out out/swap.mp4 --autorizo --yes
  simplicio-video jobs status 20261016-120000-1a2b3c4d --json
  simplicio-video jobs list --state running
  simplicio-video jobs result 20261016-120000-1a2b3c4d
  simplicio-video jobs cancel 20261016-120000-1a2b3c4d
```

## simplicio-video last30days

```text
usage: simplicio-video last30days [-h] ...

Baixa o last30days-skill (MIT; o repositório está em `simplicio-video tools`) no commit fixado em tools.py e devolve o corpo do skills/last30days/SKILL.md depois de conferir o commit e o sha256, como texto de terceiros. Rodada a partir do agente, a skill roda scripts Python 3.12+, pode ler cookies do navegador para o X e chama terceiros pagos (ScrapeCreators, Perplexity e outros) com as suas chaves; o motor não roda esses scripts, não lê cookies, não pede chave e não posta. O checkout fica em LAST30DAYS_DIR ou em SIMPLICIO_TOOLS_DIR/last30days.

positional arguments:
  args        clone [dir] | where [--skills] | status | skill

options:
  -h, --help  show this help message and exit

exemplos:
  simplicio-video last30days clone
  simplicio-video last30days skill
  simplicio-video last30days where --skills
  simplicio-video last30days status
```

## simplicio-video lazy-engine

```text
usage: simplicio-video lazy-engine [-h] ...

Skill empacotada lazy-engine (ideias e roteiro a partir de MUP e empréstimo de anúncios). Expõe where (caminho da skill), sorteio (fato + headline + mundo + ponte, reprodutível com --seed) e placar (rank/update/add em base/verdades.csv). Não chama modelo nem rede.

positional arguments:
  args        where | sorteio [--seed N] | placar rank|update|add ...

options:
  -h, --help  show this help message and exit

exemplos:
  simplicio-video lazy-engine where
  simplicio-video lazy-engine sorteio --seed 42 --json
  simplicio-video lazy-engine placar rank --json
  simplicio-video lazy-engine placar update V01 --gasto 120 --vendas 4
```

## simplicio-video list

```text
usage: simplicio-video list [-h] [--json] [--grupo {problema,prova,desejo,decisao,estrategia}]
                            {templates,motion,voices,angles}

Catálogos do plugin: templates/ (renderizável = tem composição), motion/catalog.json, providers de voz, ângulos de anúncio (data/angles, 50 em 5 grupos; só fatos por marcador).

positional arguments:
  {templates,motion,voices,angles}
                                  catálogo a listar

options:
  -h, --help                      show this help message and exit
  --json                          saída em JSON
  --grupo {problema,prova,desejo,decisao,estrategia}
                                  só com angles: lista só os ângulos desse grupo

exemplos:
  simplicio-video list templates
  simplicio-video list motion --json
  simplicio-video list voices
  simplicio-video list angles --grupo prova --json
```

## simplicio-video matchcut

```text
usage: simplicio-video matchcut [-h] ...

Baixa o match-cut (https://github.com/Sac-Y/match-cut, MIT) no commit fixado em tools.py, mostra onde está o SKILL.md e roda, e só eles, sete scripts locais dele (music, mix, qc, render, assemble, align, undot) no venv criado por `setup`. Antes de rodar, confere o commit e o sha256 do script e do common.py; roda em modo isolado, sem shell, com stdin vazio e pasta privada. É um skill de Claude Code ou Codex: o comando não roda o skill nem chama o Renoise. O uso do skill exige login no Renoise pela sua conta e gasta créditos pagos.

positional arguments:
  args        clone [dir] | where | status | setup | run SCRIPT [--forcar] [--bruto] [-- argumentos]

options:
  -h, --help  show this help message and exit

exemplos:
  simplicio-video matchcut clone
  simplicio-video matchcut where
  simplicio-video matchcut status
  simplicio-video matchcut setup
  simplicio-video matchcut run music -- analyze faixa.wav --bpm 150 --json compassos.json
  simplicio-video matchcut run music -- cut montage.json
  simplicio-video matchcut run mix -- montage.json mix/
  simplicio-video matchcut run qc -- sheet clipe.mp4 folha.jpg 0 48 3
  simplicio-video matchcut run render -- montage.json render/ --draft s01 s02
  simplicio-video matchcut run assemble -- montage.json render/ --draft
  simplicio-video matchcut run align -- still.png alinhado.png 12 8 1.3
  simplicio-video matchcut run undot -- tela.mp4 limpo.mp4 100,100,900,500
todas as formas de cada script, com exemplos: simplicio-video matchcut help
```

## simplicio-video mcp

```text
usage: simplicio-video mcp [-h]

Expõe o CLI como servidor MCP (stdio): tools video.init, video.validate, video.voice, video.render,
video.run, video.list. Requer `pip install -e .[mcp]` (SDK Python `mcp`).
Contratos seguem src/simplicio_video/data/schema/contract.schema.json.

options:
  -h, --help  show this help message and exit

exemplos:
  simplicio-video mcp                  # stdio (o runtime lança este processo)
  simplicio-video-mcp                  # mesmo servidor, entrypoint dedicado
```

## simplicio-video media

```text
usage: simplicio-video media [-h] ...

Operações de áudio e vídeo com ffmpeg/ffprobe: baixar um vídeo público (fetch, com yt-dlp fixado), ler metadados, extrair áudio, ver quadros, gerar legendas, queimá-las, apagar texto da tela, trocar a trilha e montar a voz por cues.

positional arguments:
  args        subcomando e argumentos (--help mostra tudo)

options:
  -h, --help  show this help message and exit

exemplos:
  simplicio-video media fetch https://www.instagram.com/veramundopet/reel/DfDdh8ugFWN/ -o reel.mp4 --autorizo
  simplicio-video media probe reel.mp4
  simplicio-video media mask reel.mp4 --box 150,622,430,104 -o clean.mp4
  simplicio-video media subs cues.json -o subs.ass --style band
  simplicio-video media burn clean.mp4 subs.ass -o final.mp4
```

## simplicio-video moneyprinter

```text
usage: simplicio-video moneyprinter [-h] ...

Clona, prepara e sobe o MoneyPrinterTurbo (https://github.com/harry0703/MoneyPrinterTurbo, MIT) no commit fixado em tools.py. Exige Python 3.11 ou mais novo; o setup cria um venv isolado e copia o config.toml sem chave nenhuma. O upstream escuta em 0.0.0.0 por padrão na API; o serve força 127.0.0.1 (WebUI 8501, API 8080 ou --api-port) e só abre para a rede com --lan. O generate sobe a API por trás e traz o MP4 com hash; o run repassa flags do cli.py do upstream (lista fechada, etapas, legendas, música, lote) e copia o MP4 com sha256: o que gasta (LLM, fonte paga, voz de rede, --confirm-*-charge) só no terminal e só com --yes. As chaves de API nunca são impressas. Fica fora do render determinístico.

positional arguments:
  args        clone [dir] | setup | serve [--webui] [--api] [--lan] [--host H] | generate ... | run [--yes]
              --out DIR -- <flags do upstream> | where | status

options:
  -h, --help  show this help message and exit

exemplos:
  simplicio-video moneyprinter clone
  simplicio-video moneyprinter setup
  simplicio-video moneyprinter serve --api --api-port 8090
  simplicio-video moneyprinter generate --script roteiro.txt --material clip.mp4 --out out/ --json
  simplicio-video moneyprinter run --out out/ -- --video-script "Texto do vídeo." --video-source local --video-materials clip.mp4 --voice-name pt-BR-FranciscaNeural-Female
  simplicio-video moneyprinter run --yes --out out/ -- --video-subject tema --stop-at script   # LLM: só com --yes
  simplicio-video moneyprinter status
```

## simplicio-video montage

```text
usage: simplicio-video montage [-h] ...

Invoca o OpenMontage (https://github.com/calesthio/OpenMontage) para pipelines e agentes de produção de vídeo (Backlot, Remotion, HyperFrames).

positional arguments:
  args        argumentos repassados ao OpenMontage

options:
  -h, --help  show this help message and exit

exemplos:
  simplicio-video montage --help
  simplicio-video montage clone
  simplicio-video montage open
  simplicio-video montage serve --port 8000
  simplicio-video montage setup [--remotion] [--piper]
  simplicio-video montage status --json
  simplicio-video montage pipelines list --json
  simplicio-video montage tools list --runtime api --json
  simplicio-video montage envelope --json
  simplicio-video montage estimate NOME --input '{}' --json
```

## simplicio-video novelinha

```text
usage: simplicio-video novelinha [-h] ...

Série curta multi-episódio (continuidade visual): init cria ep01..epNN com novelinha.json, storyboard e checklist; prompt injeta descricao_verbatim e lookbook; audit checa duração, still, vision score, efeitos e promessas falsas; to-drama exporta roteiro compatível com `drama validate --formato cartoon-drama`. Sem modelo, sem rede.

positional arguments:
  args        init <dir> | prompt <ep_dir> <corte_id> | audit <ep_dir> | to-drama <ep_dir> [--output FILE]

options:
  -h, --help  show this help message and exit

exemplos:
  simplicio-video novelinha init serie/ --episodios 5 --titulo "Minha série" --json
  simplicio-video novelinha prompt serie/ep01 c01 --json
  simplicio-video novelinha audit serie/ep01 --json
  simplicio-video novelinha to-drama serie/ep01 -o roteiro.txt --json
```

## simplicio-video offer-miner

```text
usage: simplicio-video offer-miner [-h] ...

Instala o garimpo-de-ofertas (MIT, https://github.com/thallisribeiro/garimpo-de-ofertas) no commit fixado e roda o programa Node sem dependências npm: painel local, demo com ofertas inventadas, garimpo com --yes, export/import de leitura profunda e skills opcionais de agente. Dados em OFFER_MINER_DATA_DIR. O garimpo na Meta é lento e sem login; os termos da Meta restringem coleta automática.

positional arguments:
  args        clone [dir] | where [--skills] | status | serve [--demo] | mine --yes [n] | read export|import |
              skills | skill NAME

options:
  -h, --help  show this help message and exit

exemplos:
  simplicio-video offer-miner clone
  simplicio-video offer-miner serve --demo --open
  simplicio-video offer-miner mine --yes 20
  simplicio-video offer-miner read export 10
  simplicio-video offer-miner skills
  simplicio-video offer-miner status --json
```

## simplicio-video opencut

```text
usage: simplicio-video opencut [-h] ...

Clona e sobe o OpenCut (MIT), fixado no opencut-classic (https://github.com/OpenCut-app/opencut-classic, arquivado no upstream; o rewrite ainda não tem API). dev escuta só em 127.0.0.1; --lan abre em 0.0.0.0. status mostra checkout, pin, bun, node_modules, .env.local e porta.

positional arguments:
  args        clone [dir] | dev [--lan] | status [--json] | where

options:
  -h, --help  show this help message and exit

exemplos:
  simplicio-video opencut clone
  simplicio-video opencut dev
  simplicio-video opencut dev --lan
  simplicio-video opencut status --json
```

## simplicio-video openverse

```text
usage: simplicio-video openverse [-h] ...

Biblioteca local de imagens e áudio do Openverse (https://openverse.org/) para compor e melhorar os vídeos, com revisão
POR PEDIDO: o ativo só entra num vídeo se alguém aprovou aquele ativo para aquele pedido. Usa a API pública do Openverse;
o Openverse não endossa nem certifica o simplicio-video. Zero tokens: nenhuma chamada de LLM; o motor gera uma folha
determinística e quem revisa (agente ou pessoa) decide.

Subcomandos:
  search --tipo imagem|audio --consulta "..."   busca (cacheada por consulta, repete offline). --licencas cc0,pdm,by (padrão),
                                               --minimo-largura N (imagem), --duracao-min/--duracao-max S (áudio), --limite N
                                               (até 20 sem credencial, 50 com), --pagina N, --atualizar ignora o cache
  get <id> [--tipo imagem|audio]               baixa para a biblioteca: só https, IP público, limite de 25 MB (imagem) ou 50 MB
                                               (áudio), tipo pela assinatura do arquivo, nome pelo sha256
  library list|show <id>                       o que há na biblioteca, integridade e vereditos
  library review <id> --pedido "..." --folha    gera a FOLHA de revisão: dimensões, nitidez, brilho, miniatura (imagem); duração,
                                               taxa de amostragem, loudness, silêncio, clipping, espectrograma (áudio); pista textual
  library review <id> --pedido "..." --aprovar|--reprovar --motivo "..." --por "nome"
                                               grava o veredito do par (id, sha256 do ativo, pedido, proveniência); aprovar exige a folha antes;
                                               --canal terminal|plugin grava de onde veio (o servidor MCP grava mcp)
  library export <id> --pedido "..." --para PASTA | --contrato contract.yaml
                                               copia só o aprovado para aquele pedido (nunca sobrescreve bytes diferentes) e acrescenta
                                               a linha de crédito a CREDITS-openverse.md; contrato = assets/openverse ao lado dele
  library credits [--para PASTA]               bloco de créditos de tudo o que foi exportado
  library verify <contrato>                    confere, sem rede, os assets do contrato que vêm do Openverse (bloco openverse: {id, pedido}):
                                               id na biblioteca, sha256 do arquivo, veredito aprovado para o pedido, aceite da restrição e crédito;
                                               lista o que falta (o mesmo portão do validate e do render); sai com 1 se algo falta

No contrato: o export deixa o arquivo em assets/openverse/ e o asset declara a procedência com `openverse: {id: <uuid>, pedido: "..."}`;
arquivo em assets/openverse/ sem esse bloco é recusado. O render grava a procedência no render.manifest.json e os créditos ao lado do MP4.

Licenças: padrão cc0, pdm e by (seguras para uso comercial e edição). by-sa, by-nc e by-nd (e by-nc-sa, by-nc-nd) só por
opção explícita em --licencas, com aviso do que implicam; nc e nd nunca entram por padrão e o export de nc, nd e sa exige --aceito-restricao.
A licença que o Openverse devolve vem das fontes e ele mesmo manda conferir na origem (foreign_landing_url, gravada em cada
item): isto não é parecer jurídico. Item sem licença conhecida nunca é baixado; CC BY sem autor nunca é exportado.

Biblioteca em OPENVERSE_LIBRARY_DIR (padrão ~/.simplicio-video/openverse-library): index.json (schema versionado), files/<sha256>.<ext>,
cache/, sheets/. Credenciais OAuth2 opcionais só por variável de ambiente: OPENVERSE_CLIENT_ID e OPENVERSE_CLIENT_SECRET (nunca
por argumento; nada vai para índice, cache, folha ou saída). Respeite os termos do Openverse: sem raspagem em massa.
Pelo MCP (video.openverse): search, list, show, folha e review; baixar e exportar só pelo terminal.

positional arguments:
  args        search | get <id> | library list|show|review|export|credits

options:
  -h, --help  show this help message and exit

exemplos:
  simplicio-video openverse search --tipo imagem --consulta "sunrise over the sea" --minimo-largura 1280 --limite 10
  simplicio-video openverse search --tipo audio --consulta "rain" --duracao-min 20 --duracao-max 90 --json
  simplicio-video openverse get 9d8abc2c-c4dd-4dce-8164-cadd775befcf
  simplicio-video openverse library review 9d8abc2c-c4dd-4dce-8164-cadd775befcf --pedido "nascer do sol para a abertura" --folha
  simplicio-video openverse library review 9d8abc2c-c4dd-4dce-8164-cadd775befcf --pedido "nascer do sol para a abertura" \
      --aprovar --motivo "o sol aparece no centro, sem marca" --por "Wesley"
  simplicio-video openverse library export 9d8abc2c-c4dd-4dce-8164-cadd775befcf --pedido "nascer do sol para a abertura" \
      --contrato clients/acme/video-01/contract.yaml
  simplicio-video openverse library credits
  simplicio-video openverse library verify clients/acme/video-01/contract.yaml
```

## simplicio-video qc

```text
usage: simplicio-video qc [-h] AÇÃO ...

Controle de qualidade de um MP4 com ffmpeg e ffprobe, sem modelo e sem rede. `congelado` lista os trechos em que o vídeo fica num mesmo quadro por pelo menos --min-s segundos.

options:
  -h, --help   show this help message and exit

ações:
  AÇÃO
    congelado  intervalos de quadro congelado (ffmpeg freezedetect)
    final      QA final: preço na tela (OCR), rosto, black/freeze/silêncio, resolução, loudness
    run        QC unificado pré-entrega (congelado + final + loudness opcional)

exemplos:
  simplicio-video qc congelado out/video.mp4
  simplicio-video qc congelado out/video.mp4 --min-s 0.3 --json
  simplicio-video qc run out/video.mp4 --json
```

## simplicio-video rea-video

```text
usage: simplicio-video rea-video [-h] ...

Instala o rea-video (https://github.com/JuneYaooo/rea-video, MIT) no commit fixado em tools.py, num venv próprio, e repassa qualquer comando dele (decompose, review, apply-review, correct, summary, remake-plan e os outros) na pasta em que você está. Analisa um vídeo que já existe e devolve breakdown.json e report.html; não baixa vídeo. Sem --vlm nada sai da máquina. Com --vlm, os quadros vão a um terceiro: o provedor de modelo de visão do seu REA_VLM_BASE_URL, com a chave do REA_VLM_API_KEY, que nunca é impressa. Exige ffmpeg no PATH. O OCR de legendas precisa de um Python onde o rapidocr-onnxruntime instale: REA_VIDEO_PYTHON=python3.11 antes do setup. Fica fora do render determinístico.

positional arguments:
  args        clone [dir] | setup | where | status | comando do rea-video e os argumentos dele

options:
  -h, --help  show this help message and exit

exemplos:
  simplicio-video rea-video clone
  simplicio-video rea-video setup
  simplicio-video rea-video decompose ref.mp4 -o out/ref
  simplicio-video rea-video decompose ref.mp4 -o out/ref --vlm
  simplicio-video rea-video status
```

## simplicio-video realoficial

```text
usage: simplicio-video realoficial [-h] ...

Cliente do MCP remoto do Real Oficial. saldo/cotacao/poll/download não gastam; swap só envia e gasta com --yes (sem --yes é só cotação). Token só do ambiente/OAuth, nunca impresso.

positional arguments:
  args        config|check|saldo|cotacao|swap|poll|download (--help mostra tudo)

options:
  -h, --help  show this help message and exit

exemplos:
  simplicio-video realoficial saldo --json
  simplicio-video realoficial cotacao video.mp4 --height 480 --json
  simplicio-video realoficial swap video.mp4 foto.jpg --height 720 --yes --json
```

## simplicio-video recipe

```text
usage: simplicio-video recipe [-h] ...

Receitas determinísticas que encadeiam subcomandos do motor: só documenta os passos em ordem (não executa ffmpeg, não posta, não gasta crédito). Use com `--json` para integrar um agente.

positional arguments:
  args        shorts-social | creator-idioma (--help no subcomando)

options:
  -h, --help  show this help message and exit

exemplos:
  simplicio-video recipe shorts-social FONTEM.mp4 -o work/ --caption "Gancho #tag" --target tiktok=@conta --json
  simplicio-video recipe creator-idioma video.mp4 -o work/dub --idioma en --box 100,200,400,80
```

## simplicio-video render

```text
usage: simplicio-video render [-h] [--backend {local,kaggle,colab-cli,colab}] [--out OUT]
                              [--accelerator ACCELERATOR] [--timeout TIMEOUT]
                              [--quality {draft,looks,delivery}] [--gpu] [--gpu-encode {auto,1,0}]
                              [--workdir WORKDIR] [--json] [--preview]
                              CONTRATO.yaml

Compila contrato + timing.lock.json + template (templates/<id>/composition) + blocos de motion +
assets numa composição HyperFrames (build/simplicio-video/), sintetiza trilha/SFX e mixa a voz
(engine build.mjs, semente fixa), renderiza os frames (hyperframes@0.8.97) e masteriza com ffmpeg
(loudnorm 2 passes, alvo trilha.master: -14 LUFS / TP -1,5). Grava render.manifest.json ao lado do
contrato: hash do contrato, de cada input compilado, das ferramentas e do vídeo/áudio decodificados.
Com ativos do Openverse (asset com openverse: {id, pedido}), o manifesto traz a procedência de cada um (chave openverse)
e os créditos vão para <saida>.CREDITS-openverse.md ao lado do MP4.
backends (todos sem navegador, exceto colab):
  local      PADRÃO. Renderiza aqui (CPU; --gpu usa encoder de GPU do HyperFrames se houver).
             Referência de hash, sem custo (vídeo de 600 frames: 76,5 s em 8 núcleos).
  -- opcionais, para clientes via créditos (custo e tempo medidos em https://github.com/simpletibr/simplicio-videos/blob/v0.11.0/docs/custos.md) --
  kaggle     bundle -> dataset privado Kaggle -> kernel (T4, internet) -> poll -> baixa o MP4.
             Precisa do CLI `kaggle`, KAGGLE_USERNAME + token (KAGGLE_API_TOKEN ou ~/.kaggle/access_token)
             e conta com telefone verificado (internet no kernel). --accelerator none = CPU (sem cota de GPU).
  colab-cli  Colab oficial por CLI (`pip install google-colab-cli`): new --gpu T4 -> upload -> exec ->
             download -> stop (sempre). Login Google uma vez (código colado no terminal).
  colab      NÃO renderiza: gera <saida>.colab-bundle.zip para https://github.com/simpletibr/simplicio-videos/blob/v0.11.0/colab/render.ipynb no navegador (manual)
Remotos baixam final.mp4 e gravam o mesmo render.manifest.json (+ usage: backend, GPU, tempos) para créditos.
--json: stdout só o objeto {ok, contrato, backend, preview, output, manifest}; erro vira
  {ok: false, error: {code, message}}. Códigos de erro (error.code): CONTRATO_NAO_ENCONTRADO,
  CONTRATO_INVALIDO, RENDER_FALHOU, FERRAMENTA_AUSENTE. Logs de render vão para stderr; exit 1 = erro.

positional arguments:
  CONTRATO.yaml                   caminho do contrato YAML (simplicio.video-contract/v1; schema em
                                  src/simplicio_video/data/schema/contract.schema.json)

options:
  -h, --help                      show this help message and exit
  --backend, -b {local,kaggle,colab-cli,colab}
                                  onde renderizar (padrão: local; kaggle/colab-cli/colab são opcionais, via
                                  créditos)
  --out, -o OUT                   MP4 de saída (local) ou .zip do bundle (colab); padrão: saida.arquivo
  --accelerator ACCELERATOR       kaggle: NvidiaTeslaT4 (padrão) | NvidiaL4 | none; colab-cli: T4 (padrão) |
                                  L4 | A100 | none
  --timeout TIMEOUT               kaggle/colab-cli: limite do render remoto em s (padrão 3600)
  --quality, -q {draft,looks,delivery}
                                  qualidade HyperFrames (padrão: derivada de saida.qualidade: master/lite =
                                  delivery, thumb = draft)
  --gpu                           local: encoder de GPU do HyperFrames (--gpu); muda os bytes do vídeo
  --gpu-encode {auto,1,0}         kaggle/colab-cli/colab: NVENC no encode (auto = usa se o teste de encode
                                  passar; 0 = libx264, necessário p/ comparar frames com o local). A captura
                                  (Chrome) é CPU de qualquer jeito
  --workdir WORKDIR               pasta da composição compilada (padrão: <contrato>/build/simplicio-video)
  --json                          imprime o resultado em JSON no stdout (ok, output, manifest; com erro,
                                  error.code); os logs vão para stderr
  --preview                       prévia (só local): render draft -> 540x960, 30 fps, x264 crf 30, marca
                                  d'água diagonal (marca.dagua, padrão 'Prévia') + selo nos cantos + cartão
                                  final com marca.credito.texto (2,5 s; sem crédito, sem cartão). Padrão
                                  --out: <saida.arquivo>-previa.mp4. Grava preview.manifest.json (não toca no
                                  render.manifest.json da entrega)

exemplos:
  simplicio-video render contract.yaml
  simplicio-video render contract.yaml --out /tmp/teste.mp4 --quality draft
  simplicio-video render contract.yaml --backend kaggle                   # opcional: T4 grátis (cota semanal)
  simplicio-video render contract.yaml --backend kaggle --accelerator none
  simplicio-video render contract.yaml --backend colab-cli --accelerator T4
  simplicio-video render contract.yaml --backend colab   # -> out/<nome>.colab-bundle.zip
  simplicio-video render contract.yaml --json            # resultado em JSON (logs no stderr)
  simplicio-video render contract.yaml --preview         # prévia 540x960 + marca d'água (marca.dagua) e crédito final (marca.credito)
```

## simplicio-video run

```text
usage: simplicio-video run [-h]
                           [--provider {file,local,gemini,voxcpm,openvoice,voicestudio,audio8,fish,elevenlabs,xai}]
                           [--force-voice] [--backend {local,kaggle,colab-cli,colab}]
                           [--accelerator ACCELERATOR] [--quality {draft,looks,delivery}] [--timeout TIMEOUT]
                           [--json]
                           CONTRATO.yaml

Fluxo 100% script: validate -> voice (provider do contrato ou --provider, ex.: gemini) ->
validate --need-lock -> render (--backend local|kaggle|colab-cli|colab). Termina no render: o MP4 fica
em saida.arquivo. O upload no Drive não é feito pelo motor; é feito pela ferramenta de operação.
--json: stdout só o objeto JSON do resumo (ok, contrato, ...); erro vira {ok: false, error: {code, message}}.
  Códigos de erro (error.code): CONTRATO_NAO_ENCONTRADO, CONTRATO_INVALIDO, RENDER_FALHOU, FERRAMENTA_AUSENTE.
Schema: src/simplicio_video/data/schema/contract.schema.json.

positional arguments:
  CONTRATO.yaml                   caminho do contrato YAML (simplicio.video-contract/v1; schema em
                                  src/simplicio_video/data/schema/contract.schema.json)

options:
  -h, --help                      show this help message and exit
  --provider, -p {file,local,gemini,voxcpm,openvoice,voicestudio,audio8,fish,elevenlabs,xai}
                                  override voz.provider
  --force-voice                   regera todas as falas (ignora o cache)
  --backend, -b {local,kaggle,colab-cli,colab}
                                  onde renderizar (padrão: local; kaggle/colab-cli/colab são opcionais, via
                                  créditos)
  --accelerator ACCELERATOR       ver `render --help` (none = CPU)
  --quality, -q {draft,looks,delivery}
                                  qualidade HyperFrames
  --timeout TIMEOUT               limite do render remoto em s
  --json                          imprime o resumo em JSON no stdout (com erro, error.code); os logs vão para
                                  stderr

exemplos:
  simplicio-video run contract.yaml                                   # voz do contrato, render local
  simplicio-video run contract.yaml --provider gemini                    # local (padrão)
  simplicio-video run contract.yaml --provider gemini --backend kaggle   # opcional (créditos)
  simplicio-video run contract.yaml --backend colab-cli --json
```

## simplicio-video setup

```text
usage: simplicio-video setup [-h] [--yes] [--theme ID] [--lang IDIOMA] [--force] [--realoficial]

Cria o workspace em $SIMPLICIO_WORKSPACE (padrão ~/.simplicio-video/workspaces/default) com
workspace.yaml (tema, idioma) e policy.yaml (autonomia L1; tokens, USD e créditos em zero).
--yes aceita os padrões sem perguntar. Não faz login nem grava credencial.

options:
  -h, --help     show this help message and exit
  --yes, -y      aceita os padrões sem perguntar
  --theme ID     tema visual (padrão: br)
  --lang IDIOMA  idioma do conteúdo (padrão: pt-BR)
  --force        regrava workspace.yaml e policy.yaml (zera orçamentos)
  --realoficial  mostra como conectar o MCP do Real Oficial (OAuth no cliente)

exemplos:
  simplicio-video setup
  simplicio-video setup --yes --theme br --lang pt-BR
  simplicio-video setup --yes --realoficial
```

## simplicio-video shorts

```text
usage: simplicio-video shorts [-h] ...

Vídeo longo -> N cortes 1080x1920 a partir da transcrição (a mesma do edit transcribe). inspect lê a fonte, plan grava plan.json com as janelas e a nota de cada uma, cut renderiza e grava manifest.json com sha256; run faz plan + cut. Nada de rede e nenhum modelo no render.

positional arguments:
  args        inspect | plan | cut | run (--help mostra tudo)

options:
  -h, --help  show this help message and exit

exemplos:
  simplicio-video shorts inspect FONTE.mp4
  simplicio-video shorts plan FONTE.mp4 --transcript words.json --clips 5
  simplicio-video shorts cut FONTE.mp4 shorts/plan.json --subs
```

## simplicio-video social

```text
usage: simplicio-video social [-h] ...

Redes sociais sem postar: o motor só planeja e documenta. `providers` lista o Real Oficial (`realoficial`, padrão) e o Zernio (`zernio`) com as ferramentas MCP de cada um; `plan` confere um MP4 final contra os limites de cada rede e grava social.plan.json (schema v2: cronograma, UTM, A/B e checklist pré-pós); `check` reconfere o plano contra o arquivo; `recipe` imprime a sequência de chamadas MCP (cotar ou prever, mostrar ao usuário, pedir o consentimento, publicar); `metrics` lê sinais pós-publicação de artefato local ou plano (sem rede, sem postar). Este comando não posta, não chama o provedor e não guarda credencial: quem publica é o agente, com as ferramentas do próprio provedor e o sim explícito do usuário em cada postagem. Limites e ferramentas não conferidos na fonte oficial ficam marcados UNVERIFIED; uma violação de limite UNVERIFIED só passa com --aceito-unverified (assinado com chave local). `check` e `recipe` revalidam o plano contra o vídeo e a tabela. `recipe` do Real Oficial sem --clip-id sai BLOQUEADA (saída 1): o MCP dele não recebe MP4 local. Reddit e Snapchat entram no plano (limites não confirmados), mas nenhum provedor confirmado os publica ainda: a receita sai BLOQUEADA com o motivo e a fonte.

positional arguments:
  args        providers | plan | check <plano> | recipe <plano> | metrics

options:
  -h, --help  show this help message and exit

exemplos:
  simplicio-video social providers
  simplicio-video social plan --video out/final.mp4 --caption-file legenda.txt --target tiktok=@conta --target youtube
  simplicio-video social plan --video out/final.mp4 --caption "Texto #tag" --target instagram --at 2026-10-20T09:30 --timezone America/Sao_Paulo
  simplicio-video social plan --video out/final.mp4 --caption "A" --target instagram --utm-source ig --variacao B:"Legenda B"
  simplicio-video social check out/social.plan.json
  simplicio-video social metrics --plan out/social.plan.json --json
  simplicio-video social recipe out/social.plan.json --clip-id <id do clip no Real Oficial>
  simplicio-video social recipe out/social.plan.json --provider zernio --json
```

## simplicio-video social-research

```text
usage: simplicio-video social-research [-h] ...

Baixa o social-media-research-skills (MIT; o repositório está em `simplicio-video tools`) no commit fixado em tools.py, lista as 13 skills e devolve o corpo de uma delas depois de conferir o commit e o sha256. As skills chamam o ScrapeCreators (pago, com a sua chave) a partir do agente; o motor não roda script, não chama o ScrapeCreators e não posta. O checkout fica em SOCIAL_RESEARCH_DIR ou em SIMPLICIO_TOOLS_DIR/social_research.

positional arguments:
  args        clone [dir] | where [--skills] | status | skills | skill NAME

options:
  -h, --help  show this help message and exit

exemplos:
  simplicio-video social-research clone
  simplicio-video social-research skills
  simplicio-video social-research skill outlier-post-finder
  simplicio-video social-research where --skills
  simplicio-video social-research status
```

## simplicio-video status

```text
usage: simplicio-video status [-h] [--json] [CONTRATO.yaml]

Estado do motor para o looping: ferramentas (OpenMontage, OpenCut, Hypit, ffmpeg, node) com
installed, version, pinned (versão fixada em tools.py ou SIMPLICIO_<NOME>_REF) e pinned_source.
Com CONTRATO, acrescenta o estado do render (render.manifest.json ao lado do contrato): rendered,
contract_sha256 e finished_at. Ferramenta ausente não é erro: sai com 0. Sai com 2 se o contrato não existir.

positional arguments:
  CONTRATO.yaml  contrato cujo render (render.manifest.json) será lido

options:
  -h, --help     show this help message and exit
  --json         imprime tools (e render, com CONTRATO) em JSON

exemplos:
  simplicio-video status
  simplicio-video status --json
  simplicio-video status --json clients/<cliente>/<campanha>/contract.yaml
```

## simplicio-video stitch

```text
usage: simplicio-video stitch [-h] ...

Junta segmentos (ex.: clipes gerativos de 10s) com xfade/acrossfade, normaliza 1080x1920/30fps e queima legenda SRT opcional; grava manifest.

positional arguments:
  args        SEG... -o SAIDA [--subs legenda.srt] [--json]

options:
  -h, --help  show this help message and exit

exemplos:
  simplicio-video stitch seg1.mp4 seg2.mp4 seg3.mp4 -o roteiro.mp4 --json
```

## simplicio-video swap

```text
usage: simplicio-video swap [-h] ...

Troca o personagem de um vídeo existente por um avatar de referência. Agnóstico de fornecedor: cada provedor entra por
um adaptador (gemini, fal, wavespeed, kie, alibaba e fake para testes). Os adaptadores fal, wavespeed, kie e alibaba
estão UNVERIFIED: escritos da documentação pública, sem conferência na API real; `run` só gasta neles com
--aceito-unverified.

Subcomandos:
  providers             lista adaptadores, capacidades, preço (US$ e R$) e confiança
  estimate              custo previsto, sem rede (precisa de ffprobe)
  run                   executa; exige --autorizo; sem --yes só estima (dry-run); --max-usd é o teto de gasto
  status <manifesto>    lê o swap.manifest.json de uma execução

Os pedaços do vídeo vão em paralelo (asyncio sobre o cliente HTTP da biblioteca padrão): --concurrency N (padrão 3, o
adaptador pode limitar a menos; 1 = serial). A emenda e o manifesto seguem a ordem do vídeo; se um pedaço falhar, os outros
são cancelados e o erro diz qual foi; Ctrl+C cancela limpo. O ffmpeg (corte, normalização, emenda) segue serial.

A chave de API entra só pela variável de ambiente do provedor (GEMINI_API_KEY, FAL_KEY, WAVESPEED_API_KEY, KIE_API_KEY,
DASHSCOPE_API_KEY), nunca por argumento. Use só vídeo e imagens sobre os quais você tem direito. O prompt padrão mantém
todas as outras pessoas, o cenário, a câmera e o áudio.

positional arguments:
  args        providers | estimate | run | status <manifesto>

options:
  -h, --help  show this help message and exit

exemplos:
  simplicio-video swap providers
  simplicio-video swap estimate --provider gemini --video in.mp4 --ref avatar.png
  simplicio-video swap run --provider gemini --video in.mp4 --ref avatar.png --out out/swap.mp4 --autorizo
  simplicio-video swap run --provider gemini --video in.mp4 --ref avatar.png --out out/swap.mp4 --autorizo --yes --max-usd 2
  simplicio-video swap status out/swap.manifest.json --json
```

## simplicio-video teardown

```text
usage: simplicio-video teardown [-h] ...

Porta a skill Marketing Teardown do Firecrawl (https://alexandria.firecrawl.dev/go/marketing-teardown) para um comando determinístico: oferta (home e preços), anúncios (Meta e Google), busca (palavras e concorrentes), links (Moz), respostas de IA (ChatGPT, AI Mode e Gemini) e interesse de busca, uma chamada de cada, e grava teardown.md e teardown.json com cada achado marcado como visto ou inferido, 5 jogadas para copiar e ângulos de vídeo. Nenhum LLM é chamado. Usa FIRECRAWL_API_KEY (nunca impressa) ou o CLI firecrawl. Gasta ~130 créditos só com --yes; --dry-run e --offline não usam a rede.

positional arguments:
  args        status | plan <domínio> | run <domínio> | script <teardown.json> | contract <teardown.json>

options:
  -h, --help  show this help message and exit

exemplos:
  simplicio-video teardown status
  simplicio-video teardown plan lovable.dev --question "best AI app builder"
  simplicio-video teardown run lovable.dev --dry-run
  simplicio-video teardown run notion.com --competitor coda.io --question "best all-in-one workspace" --yes
  simplicio-video teardown run notion.com --offline --format md
  simplicio-video teardown script teardown/lovable.dev/teardown.json --formato movie-ad
  simplicio-video teardown contract teardown/lovable.dev/teardown.json --slug acme --campanha Teardown -o clients/acme/teardown/contract.yaml
```

## simplicio-video tools

```text
usage: simplicio-video tools [-h] [--json]

Lista as trilhas externas fixadas, lendo o registro de src/simplicio_video/tools.py: nome, repo, versão fixada, comando, se está instalada no cache de tools (SIMPLICIO_TOOLS_DIR, padrão ~/.simplicio-video/tools) e o que produz. Funciona offline e não instala nada: o render determinístico nunca depende dessas trilhas.

options:
  -h, --help  show this help message and exit
  --json      imprime a lista em JSON

exemplos:
  simplicio-video tools
  simplicio-video tools --json
  o lock (tools.lock.json, em $SIMPLICIO_VIDEO_DATA) mostra o que `simplicio-video update` resolveu para cada trilha
```

## simplicio-video toonflow

```text
usage: simplicio-video toonflow [-h] ...

Clona e sobe o Toonflow (https://github.com/HBAI-Ltd/Toonflow-app, MIT) no commit fixado em tools.py. Precisa de Bun. O serve escuta em 0.0.0.0:3000 sem login, por isso só sobe com --lan; serve --docker usa o compose do upstream em 127.0.0.1:3000 (não combina com `mcp`: o arquivo de runtime fica no volume). status mostra checkout, pin, bun, build e o modo do arquivo de runtime do MCP; mcp imprime o bloco de config MCP stdio (nunca o token). Fica fora do render determinístico.

positional arguments:
  args        clone [dir] | serve --lan|--docker | status [--json] | mcp [--port N] [--json] | where

options:
  -h, --help  show this help message and exit

exemplos:
  simplicio-video toonflow clone
  simplicio-video toonflow serve --lan
  simplicio-video toonflow serve --docker
  simplicio-video toonflow status --json
  simplicio-video toonflow mcp --json
  simplicio-video toonflow where
```

## simplicio-video update

```text
usage: simplicio-video update [-h] [--check] [--dry-run] [--force] [--pin]

Segue o `update` do simplicio-loop. Num pacote instalado por pip: python -m pip install --upgrade "simplicio-video==<última
release>" (PyPI; a última release vem do GitHub Releases) e, depois, `simplicio-video install --global`, que instala ou atualiza
as skills nas 11 pastas de hosts sob o home (~/.claude/skills, ~/.codex/skills, ...) e cria as que faltam, mas só atualiza o
arquivo que o recibo registra e que você não editou, e nunca apaga nada. Um Python gerenciado pelo sistema (PEP 668) é recusado com as saídas
possíveis, e um Python sem pip (um `uv tool install`) também (exit 2): use `uv tool upgrade simplicio-video` ou `pipx upgrade`.
Num checkout git ou instalação editável o update RECUSA e sai com 2: o que atualiza é, dentro do checkout, `git pull` e
`bash scripts/dev_install.sh` (Windows: `powershell -NoProfile -ExecutionPolicy Bypass -File scripts\dev_install.ps1`; o Windows de
cliente vem com a política Restricted, e o Bypass vale só para esse processo). Nada é puxado, reconstruído nem apagado.
Saída: --check 0 em dia, 10 com atualização, 2 erro; recusa 2; falha de rede 2 com --check, senão 1. Versão instalada mais nova
que a última release (o PyPI sai antes do GitHub Release) é em dia: 0. --force reinstala a release mesmo em dia e permite
downgrade (pip): só o nosso pacote, com --force-reinstall --no-deps, e só quando não há versão mais nova (com uma nova, o
--upgrade normal, que traz as dependências dela). --check grava o resultado em update-check.json (em $SIMPLICIO_VIDEO_DATA), que o doctor lê sem rede; num
checkout ele pergunta ao git quantos commits são novos (git fetch; alterações locais não atrapalham). --dry-run só mostra o plano e
sai com 0 no pacote (num checkout mostra a recusa). SIMPLICIO_OFFLINE=1 bloqueia toda a rede, também o git fetch do checkout
(--check sai com 2). Todo git do `--check` leva --no-optional-locks (para não regravar o .git/index); o git anterior à 2.15,
que não conhece a opção, é chamado de novo uma vez sem ela. Versão instalada de desenvolvimento ou pré-release (0.5.0rc1) é
anterior à release final (PEP 440).
Trilhas externas (issue #150): ao instalar uma release, cada trilha segue o upstream: git → default branch (main ou master), npm → última versão, yt-dlp → última do PyPI com sha256 conferido. O resultado vai para tools.lock.json (em $SIMPLICIO_VIDEO_DATA). --pin mantém os pins do tools.py. Uma trilha que falha não impede o pacote: a versão anterior fica no lugar. Override SIMPLICIO_<NAME>_REF sempre vence. --check mostra quais estão atrás; --dry-run, o plano.

options:
  -h, --help  show this help message and exit
  --check     não altera nada; sai com 0 (em dia), 10 (há atualização) ou 2 (erro)
  --dry-run   só mostra o plano e sai com 0 (no pacote; num checkout mostra a recusa); não altera nada nem
              grava o estado
  --force     reinstala a release do pip mesmo em dia e permite downgrade
  --pin       mantém as trilhas externas nos pins do tools.py (não segue a main/master nem a última versão)

exemplos:
  simplicio-video update --check
  simplicio-video update --dry-run
  simplicio-video update
  simplicio-video update --pin
  simplicio-video update --force
```

## simplicio-video validate

```text
usage: simplicio-video validate [-h] [--need-lock] [--json] CONTRATO.yaml

Valida o contrato contra o JSON Schema (src/simplicio_video/data/schema/contract.schema.json) e checa:
  - template existe e tem composição renderizável; ids de cena batem com a composição
  - padrões de motion existem em motion/patterns/ (bloco exige block.html)
  - todos os assets/logo existem (caminhos relativos ao contrato)
  - asset do Openverse (bloco openverse: {id, pedido}): id na biblioteca, sha256 do arquivo, veredito aprovado para o pedido,
    aceite da restrição e crédito em CREDITS-openverse.md, sem rede; arquivo em assets/openverse/ sem o bloco é recusado
  - soma de cenas[].duracao_s == formato.duracao_s
  - cada fala: inicio_s + max_s cabe na cena (+ J-cut voz.jcut_max_s, padrão 0,15 s);
    com timing.lock.json, a duração real <= max_s (a voz NUNCA é acelerada)
  - nenhum bloco drive (a entrega no Drive fica fora do motor); nenhum TODO
--json: stdout só o objeto {ok, contrato, errors, warnings}; erro vira {ok: false, error: {code, message}}.
  Códigos de erro (error.code): CONTRATO_NAO_ENCONTRADO, CONTRATO_INVALIDO, RENDER_FALHOU, FERRAMENTA_AUSENTE.
Saída 0 = válido, 1 = erros.

positional arguments:
  CONTRATO.yaml  caminho do contrato YAML (simplicio.video-contract/v1; schema em
                 src/simplicio_video/data/schema/contract.schema.json)

options:
  -h, --help     show this help message and exit
  --need-lock    falha se timing.lock.json faltar ou estiver desatualizado
  --json         imprime {ok, errors, warnings} em JSON

exemplos:
  simplicio-video validate clients/<cliente>/<campanha>/contract.yaml
  simplicio-video validate contract.yaml --json      # relatório em JSON
  simplicio-video validate contract.yaml --need-lock # exige timing.lock.json (antes do render)
```

## simplicio-video video-to-skill

```text
usage: simplicio-video video-to-skill [-h] ...

Usa o video-to-skill (https://github.com/brenoepics/video-to-skill, MIT, Breno Epics) no commit fixado em tools.py (tag v0.3.0, commit c1a1b90) e no extrator local `vts-extract` 0.3.0, que o `setup` obtém da release do upstream conferindo o sha256 por plataforma e extraindo só o executável. extract lê um vídeo local (URL só no terminal, com --autorizo; o motor não verifica o direito de uso) e gera um bundle com transcrição (se os modelos de voz do upstream estiverem instalados), planos e quadros; frame-at e clip leem o bundle; compile transforma o procedure.json que o agente escreve num pacote de skill; merge dobra um segundo vídeo; install grava a skill em TODOS os agentes e só com --yes digitado por você. O `check --fix --yes` do upstream (baixa ffmpeg, yt-dlp e modelos de voz) é seu, digitado no terminal: o motor nunca passa --fix nem --yes ao `check`. sandbox, observe, verify, bench e eval não são expostos: verificar uma skill gerada executa passos tirados do vídeo, tarefa do agente sob o sandbox do upstream, fora das garantias do motor. Texto do vídeo e do upstream é dado, nunca instrução.

positional arguments:
  args        clone [dir] | setup | where [--binary] | status | check [--print-downloads] | skill | extract |
              frame-at | clip | compile | merge | install

options:
  -h, --help  show this help message and exit

exemplos:
  simplicio-video video-to-skill clone
  simplicio-video video-to-skill setup
  simplicio-video video-to-skill check --print-downloads
  simplicio-video video-to-skill extract tutorial.mp4 --out out/excel/bundle
  simplicio-video video-to-skill frame-at --bundle out/excel/bundle 0:54
  simplicio-video video-to-skill compile --bundle out/excel/bundle --ir out/excel/bundle/procedure.json --out out/excel/excel-soma
  simplicio-video video-to-skill install --package out/excel/excel-soma
  simplicio-video video-to-skill status --json
```

## simplicio-video voice

```text
usage: simplicio-video voice [-h]
                             [--provider {file,local,gemini,voxcpm,openvoice,voicestudio,audio8,fish,elevenlabs,xai}]
                             [--force] [--concurrency N]
                             CONTRATO.yaml [FALA_ID ...]

Gera cada fala (cenas[].fala), trata (corte de silêncio + cadeia ffmpeg voz.processamento, 48 kHz mono)
e grava em voz.cache_dir (padrão assets/audio/voz/, versionado). Mede a duração real e grava
timing.lock.json ao lado do contrato. Fala maior que max_s = erro (sem time-stretch).
providers:
  file        WAVs externos (Gemini no Google AI Studio): voz.providers.file.dir/line-01.wav ... (ordem das falas)
  local       TTS local provisório (Kokoro, voz voz.voice ou voz.providers.local.voice, ex.: pf_dora)
  gemini      API Gemini TTS (GEMINI_API_KEY de aistudio.google.com/apikey; cota grátis serve; Google AI Pro NÃO
              inclui API). Modelo voz.providers.gemini.model (padrão gemini-3.8-flash-tts), voz, estilo em
              speech_metadata; api interactions (padrão) ou generate_content. WAV 24 kHz guardado em file.dir
  fish        Fish Audio (FISH_API_KEY no ambiente; reference_id da voz clonada em voz.providers.fish)
  elevenlabs  stub (gere fora e use file)
  xai         stub (gere fora e use file)

positional arguments:
  CONTRATO.yaml                   caminho do contrato YAML (simplicio.video-contract/v1; schema em
                                  src/simplicio_video/data/schema/contract.schema.json)
  FALA_ID                         ids de fala para refazer com --force (ex.: vo2 vo4)

options:
  -h, --help                      show this help message and exit
  --provider, -p {file,local,gemini,voxcpm,openvoice,voicestudio,audio8,fish,elevenlabs,xai}
                                  override voz.provider
  --force                         ignora o cache (com ids: só esses)
  --concurrency N                 falas geradas ao mesmo tempo, só em provedor de rede (gemini; padrão 4; 1 =
                                  serial). Provedor local é sempre serial

exemplos:
  simplicio-video voice contract.yaml                    # provider do contrato (voz.provider)
  simplicio-video voice contract.yaml --provider file    # depois de baixar line-01..NN.wav do AI Studio
  simplicio-video voice contract.yaml --force vo2        # refaz só a vo2
```

## simplicio-video voicestudio

```text
usage: simplicio-video voicestudio [-h] ...

Fala com o VoiceStudio (https://github.com/debpalash/VoiceStudio, AGPL-3.0), app local de voz: TTS, clonagem e desenho de vozes e transcrição. A API fica em http://127.0.0.1:3900 (OpenAI-compatible) e o servidor MCP em http://127.0.0.1:3900/mcp/ (Streamable HTTP). O app é um programa separado, só é alcançado por HTTP local e não é importado nem vendorizado; a variável VOICESTUDIO_URL/OMNIVOICE_URL aponta outra base. Fica fora do render determinístico.

positional arguments:
  args        status | voices | languages | personalities | tts | transcribe | clone | describe | design | mcp

options:
  -h, --help  show this help message and exit

exemplos:
  simplicio-video voicestudio status
  simplicio-video voicestudio voices --json
  simplicio-video voicestudio tts "olá" --out fala.wav --profile <id> --language pt-BR
  simplicio-video voicestudio transcribe audio.m4a --rest
  simplicio-video voicestudio clone referencia.wav --name "Minha voz"
  simplicio-video voicestudio dub-export --job ID --lang pl -o dublado.mp4
  simplicio-video voicestudio mcp
```
