"""simplicio-video command line (argparse). Every subcommand has an explicit, complete --help."""
from __future__ import annotations

import argparse
import ast
import functools
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType
from typing import Callable, Literal

from . import CONTRACT_SCHEMA_ID, HYPERFRAMES, __version__, hostos, paths, qc
from .aio import positive_int

SCHEMA_REL = "src/simplicio_video/data/schema/contract.schema.json"


def _nomes_das_tools_no_fonte() -> list[str] | None:
    """The names in `TOOLS` of mcp_server.py, read from its source (a literal list of `("video.<nome>", function, DESC)`); None when
    the file cannot be read or `TOOLS` is not a literal list of tuples that start with a string any more."""
    try:
        arvore = ast.parse(Path(__file__).with_name("mcp_server.py").read_text(encoding="utf-8"))
    except (OSError, SyntaxError, ValueError):
        return None
    for no in arvore.body:
        if isinstance(no, ast.Assign) and isinstance(no.value, ast.List) and any(isinstance(t, ast.Name) and t.id == "TOOLS" for t in no.targets):
            nomes = [e.elts[0].value for e in no.value.elts if isinstance(e, ast.Tuple) and e.elts and isinstance(e.elts[0], ast.Constant)
                     and isinstance(e.elts[0].value, str)]
            return nomes if nomes and len(nomes) == len(no.value.elts) else None
    return None


def _tools_mcp() -> str:
    """The names of the `video.*` tools of the MCP server, from its own list: the `--help` cannot forget one (it forgot 10 of 32).

    Read from the source of mcp_server.py, not by importing it: that import brings 19 modules of the package (every track) into a
    `--help` that only prints this one line. If `TOOLS` stops being a literal list it imports the module: slower, and still the
    right names (tests/test_help_leve.py fails, so nobody loses the lightness without knowing)."""
    nomes = _nomes_das_tools_no_fonte()
    if nomes is None:
        from . import mcp_server
        nomes = [nome for nome, _fn, _desc in mcp_server.TOOLS]
    return "/".join(nome.removeprefix("video.") for nome in nomes)


@functools.cache
def _main_desc() -> str:
    """The description of the main help. Computed when it is asked for (`cli.MAIN_DESC`, `build_parser`): the line of the `mcp`
    command lists the tools of the server, and `import cli` must not have to find them."""
    return f"""\
simplicio-video {__version__} — vídeo determinístico a partir de um contrato YAML ({CONTRACT_SCHEMA_ID}).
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
  mcp          servidor MCP (stdio) com as tools video.{_tools_mcp()}
  status       ferramentas (instaladas, versão, versão fixada) e, com CONTRATO, o estado do render (--json para o looping)
  install      copia as skills do simplicio-video para o host do agente (11 hosts; projeto, ou o home com --global; sem hooks); ambiente do checkout: scripts/dev_install.sh
  update       pacote pip: PyPI e reinstala as skills; checkout git: recusa (git pull e scripts/dev_install.sh); --check sai 0, 10 ou 2
  doctor       diagnóstico: Python, Node 22, ffmpeg com libass, disco, portas, credenciais, workspace
  setup        primeira execução: cria o workspace (tema, idioma, autonomia L1, orçamentos zero)

Schema do contrato: {SCHEMA_REL} (no checkout do plugin; ver `simplicio-video validate --help`).
Skill para LLMs: skills/simplicio-video/SKILL.md"""


def __getattr__(nome: str):
    """`cli.MAIN_DESC` (a text that some tests and `docs` read) is made on first use, not when the module is imported.
    `cli.do_render` is `despacho.do_render` (the dispatch of a render moved there, so the domain does not import the CLI to render),
    re-exported on first use: a top-level import would load one more module in every `--help`.
    The name is read-only and nothing is stored in the module (not in `vars`, `dir` or `import *`). The target of a monkeypatch of the
    render dispatch is `despacho.do_render`: patching `cli.do_render` has NO effect on the callers (`render`, `run`, `pipeline`,
    `mcp_server`), which read `despacho.do_render` when they render."""
    if nome == "MAIN_DESC":
        return _main_desc()
    if nome == "do_render":
        # kept off globals() on purpose: see the docstring (tests/test_despacho.py pins it)
        from .despacho import do_render
        return do_render
    raise AttributeError(f"module {__name__!r} has no attribute {nome!r}")

MAIN_EPILOG = f"""\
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
custo por vídeo (medido e oficial): {paths.doc_url('docs/custos.md')} · credenciais: {paths.doc_url('docs/decisoes/ADR-0003-fluxo-100-script.md')}"""


BACKENDS = ["local", "kaggle", "colab-cli", "colab"]


class Fmt(argparse.RawDescriptionHelpFormatter):
    def __init__(self, prog):
        super().__init__(prog, max_help_position=34, width=110)


def _contract_arg(p):
    p.add_argument("contrato", metavar="CONTRATO.yaml",
                   help=f"caminho do contrato YAML ({CONTRACT_SCHEMA_ID}; schema em {SCHEMA_REL})")


def _provider_arg(p):
    """`--provider` of `voice` and `run`: one option for both, its choices the voice providers of the registry, in its order.

    The names are read from `voz_catalogo` (plain data) and not from `voice.PROVIDERS`: `voice` brings `childio`, `voice_clone` and
    more, and a `--help` that lists the providers must not load them (tests/test_help.py, tests/test_help_leve.py). `voice.PROVIDERS`
    is built from the same table, so the choices are those of `voice.PROVIDERS`, of `list voices` and of the `voz.provider` enum of the
    schema (tests/golden/test_mcp_bordas.py pins the four). The stubs (elevenlabs, xai) stay in the list: the option overrides
    `voz.provider`, which accepts them, and `voice.run` is what refuses them, with its own message."""
    from .voz_catalogo import DESCRICOES
    p.add_argument("--provider", "-p", choices=list(DESCRICOES), help="override voz.provider")


def _ajuda_longa(only: str | None, nome: str, carrega: Callable[[], ModuleType]) -> dict[str, str]:
    """`description` and `epilog` of command `nome` when its long help lives in a module of the package (heavy: it imports the
    track, or six adapters). Only the page that is going to be printed needs them: `only` is the command whose `--help` it is;
    None = every page (the generated reference of the CLI is made from that), "" = none (the main help shows the short line of each command)."""
    if only is not None and only != nome:
        return {}
    modulo = carrega()
    return {"description": modulo.HELP_DESC, "epilog": modulo.HELP_EPILOG}


def build_parser(only: str | None = None) -> argparse.ArgumentParser:
    """The argparse of the CLI. Every command is on it, with its short line (`help=`), whatever `only` says; `only` is which command's
    long help (description and examples) is read from its module: None = all of them, a name = that one, "" = none."""
    ap = argparse.ArgumentParser(prog="simplicio-video", description=_main_desc(), epilog=MAIN_EPILOG, formatter_class=Fmt)
    ap.add_argument("--version", action="store_true",
                    help="mostra a versão do motor e sai (com --json: {version, engine})")
    ap.add_argument("--json", dest="ver_json", action="store_true", help="com --version: imprime {version, engine} em JSON")
    sub = ap.add_subparsers(dest="cmd", metavar="COMANDO", title="comandos (na ordem do fluxo)")

    p = sub.add_parser("init", formatter_class=Fmt, help="gera o esqueleto de contrato para <cliente> <campanha>",
        description="Gera um contrato-esqueleto a partir de templates/<template>/template.json: cenas, padrões de motion,\n"
                    "voz sugerida e trilha padrão. Campos com TODO precisam ser preenchidos\n"
                    f"(validate falha enquanto houver TODO). Schema: {SCHEMA_REL}.",
        epilog="exemplos:\n"
               "  simplicio-video init <cliente> <Campanha> --template saude-odontologia --nome \"<Nome do cliente>\"\n"
               "  simplicio-video init <cliente> <Campanha> --template assistencia-tecnica-games --ano 2026 \\\n"
               "      --out clients/<cliente>/<campanha>/contract.yaml")
    p.add_argument("cliente", help="slug do cliente (pasta em clients/, ex.: clinica-sorriso)")
    p.add_argument("campanha", help="campanha em Title_Case com underscore, sem acento (ex.: Dia_Criancas)")
    p.add_argument("--template", "-t", required=True, help="id do template de setor (ver `simplicio-video list templates`)")
    p.add_argument("--nome", help="nome de exibição do cliente (padrão: TODO)")
    p.add_argument("--drive-nome", help="NOME_CLIENTE no Drive (padrão: derivado de --nome/slug, ex.: Clinica_Sorriso)")
    p.add_argument("--ano", type=int, help="ano da campanha (padrão: ano atual)")
    p.add_argument("--out", "-o", type=Path, help="onde gravar (padrão: clients/<cliente>/<campanha-slug>/contract.yaml, no checkout ou, instalado por pip, na pasta atual)")
    p.add_argument("--force", action="store_true", help="sobrescreve um contrato existente")

    p = sub.add_parser("validate", formatter_class=Fmt, help="valida o contrato (schema, assets, durações, falas)",
        description=f"Valida o contrato contra o JSON Schema ({SCHEMA_REL}) e checa:\n"
                    "  - template existe e tem composição renderizável; ids de cena batem com a composição\n"
                    "  - padrões de motion existem em motion/patterns/ (bloco exige block.html)\n"
                    "  - todos os assets/logo existem (caminhos relativos ao contrato)\n"
                    "  - asset do Openverse (bloco openverse: {id, pedido}): id na biblioteca, sha256 do arquivo, veredito aprovado para o pedido,\n"
                    "    aceite da restrição e crédito em CREDITS-openverse.md, sem rede; arquivo em assets/openverse/ sem o bloco é recusado\n"
                    "  - soma de cenas[].duracao_s == formato.duracao_s\n"
                    "  - cada fala: inicio_s + max_s cabe na cena (+ J-cut voz.jcut_max_s, padrão 0,15 s);\n"
                    "    com timing.lock.json, a duração real <= max_s (a voz NUNCA é acelerada)\n"
                    "  - nenhum bloco drive (a entrega no Drive fica fora do motor); nenhum TODO\n"
                    "--json: stdout só o objeto {ok, contrato, errors, warnings}; erro vira {ok: false, error: {code, message}}.\n"
                    "  Códigos de erro (error.code): CONTRATO_NAO_ENCONTRADO, CONTRATO_INVALIDO, RENDER_FALHOU, FERRAMENTA_AUSENTE.\n"
                    "Saída 0 = válido, 1 = erros.",
        epilog="exemplos:\n  simplicio-video validate clients/<cliente>/<campanha>/contract.yaml\n"
               "  simplicio-video validate contract.yaml --json      # relatório em JSON\n"
               "  simplicio-video validate contract.yaml --need-lock # exige timing.lock.json (antes do render)")
    _contract_arg(p)
    p.add_argument("--need-lock", action="store_true", help="falha se timing.lock.json faltar ou estiver desatualizado")
    p.add_argument("--json", action="store_true", help="imprime {ok, errors, warnings} em JSON")

    p = sub.add_parser("voice", formatter_class=Fmt, help="gera/cacheia as falas e grava timing.lock.json",
        description="Gera cada fala (cenas[].fala), trata (corte de silêncio + cadeia ffmpeg voz.processamento, 48 kHz mono)\n"
                    "e grava em voz.cache_dir (padrão assets/audio/voz/, versionado). Mede a duração real e grava\n"
                    "timing.lock.json ao lado do contrato. Fala maior que max_s = erro (sem time-stretch).\n"
                    "providers:\n"
                    "  file        WAVs externos (Gemini no Google AI Studio): voz.providers.file.dir/line-01.wav ... (ordem das falas)\n"
                    "  local       TTS local provisório (Kokoro, voz voz.voice ou voz.providers.local.voice, ex.: pf_dora)\n"
                    "  gemini      API Gemini TTS (GEMINI_API_KEY de aistudio.google.com/apikey; cota grátis serve; Google AI Pro NÃO\n"
                    "              inclui API). Modelo voz.providers.gemini.model (padrão gemini-3.8-flash-tts), voz, estilo em\n"
                    "              speech_metadata; api interactions (padrão) ou generate_content. WAV 24 kHz guardado em file.dir\n"
                    "  fish        Fish Audio (FISH_API_KEY no ambiente; reference_id da voz clonada em voz.providers.fish)\n"
                    "  elevenlabs  stub (gere fora e use file)\n"
                    "  xai         stub (gere fora e use file)",
        epilog="exemplos:\n  simplicio-video voice contract.yaml                    # provider do contrato (voz.provider)\n"
               "  simplicio-video voice contract.yaml --provider file    # depois de baixar line-01..NN.wav do AI Studio\n"
               "  simplicio-video voice contract.yaml --force vo2        # refaz só a vo2")
    _contract_arg(p)
    _provider_arg(p)
    p.add_argument("--force", action="store_true", help="ignora o cache (com ids: só esses)")
    p.add_argument("--concurrency", type=positive_int, default=None, metavar="N",
                   help="falas geradas ao mesmo tempo, só em provedor de rede (gemini; padrão 4; 1 = serial). Provedor local é sempre serial")
    p.add_argument("only", nargs="*", metavar="FALA_ID", help="ids de fala para refazer com --force (ex.: vo2 vo4)")

    p = sub.add_parser("render", formatter_class=Fmt, help="compila e renderiza (padrão local; kaggle/colab-cli/colab opcionais via créditos)",
        description="Compila contrato + timing.lock.json + template (templates/<id>/composition) + blocos de motion +\n"
                    "assets numa composição HyperFrames (build/simplicio-video/), sintetiza trilha/SFX e mixa a voz\n"
                    f"(engine build.mjs, semente fixa), renderiza os frames ({HYPERFRAMES}) e masteriza com ffmpeg\n"
                    "(loudnorm 2 passes, alvo trilha.master: -14 LUFS / TP -1,5). Grava render.manifest.json ao lado do\n"
                    "contrato: hash do contrato, de cada input compilado, das ferramentas e do vídeo/áudio decodificados.\n"
                    "Com ativos do Openverse (asset com openverse: {id, pedido}), o manifesto traz a procedência de cada um (chave openverse)\n"
                    "e os créditos vão para <saida>.CREDITS-openverse.md ao lado do MP4.\n"
                    "backends (todos sem navegador, exceto colab):\n"
                    "  local      PADRÃO. Renderiza aqui (CPU; --gpu usa encoder de GPU do HyperFrames se houver).\n"
                    "             Referência de hash, sem custo (vídeo de 600 frames: 76,5 s em 8 núcleos).\n"
                    f"  -- opcionais, para clientes via créditos (custo e tempo medidos em {paths.doc_url('docs/custos.md')}) --\n"
                    "  kaggle     bundle -> dataset privado Kaggle -> kernel (T4, internet) -> poll -> baixa o MP4.\n"
                    "             Precisa do CLI `kaggle`, KAGGLE_USERNAME + token (KAGGLE_API_TOKEN ou ~/.kaggle/access_token)\n"
                    "             e conta com telefone verificado (internet no kernel). --accelerator none = CPU (sem cota de GPU).\n"
                    "  colab-cli  Colab oficial por CLI (`pip install google-colab-cli`): new --gpu T4 -> upload -> exec ->\n"
                    "             download -> stop (sempre). Login Google uma vez (código colado no terminal).\n"
                    f"  colab      NÃO renderiza: gera <saida>.colab-bundle.zip para {paths.doc_url('colab/render.ipynb')} no navegador (manual)\n"
                    "Remotos baixam final.mp4 e gravam o mesmo render.manifest.json (+ usage: backend, GPU, tempos) para créditos.\n"
                    "--json: stdout só o objeto {ok, contrato, backend, preview, output, manifest}; erro vira\n"
                    "  {ok: false, error: {code, message}}. Códigos de erro (error.code): CONTRATO_NAO_ENCONTRADO,\n"
                    "  CONTRATO_INVALIDO, RENDER_FALHOU, FERRAMENTA_AUSENTE. Logs de render vão para stderr; exit 1 = erro.",
        epilog="exemplos:\n  simplicio-video render contract.yaml\n"
               "  simplicio-video render contract.yaml --out /tmp/teste.mp4 --quality draft\n"
               "  simplicio-video render contract.yaml --backend kaggle                   # opcional: T4 grátis (cota semanal)\n"
               "  simplicio-video render contract.yaml --backend kaggle --accelerator none\n"
               "  simplicio-video render contract.yaml --backend colab-cli --accelerator T4\n"
               "  simplicio-video render contract.yaml --backend colab   # -> out/<nome>.colab-bundle.zip\n"
               "  simplicio-video render contract.yaml --json            # resultado em JSON (logs no stderr)\n"
               "  simplicio-video render contract.yaml --preview         # prévia 540x960 + marca d'água (marca.dagua) e crédito final (marca.credito)")
    _contract_arg(p)
    p.add_argument("--backend", "-b", choices=BACKENDS, default="local", help="onde renderizar (padrão: local; kaggle/colab-cli/colab são opcionais, via créditos)")
    p.add_argument("--out", "-o", type=Path, help="MP4 de saída (local) ou .zip do bundle (colab); padrão: saida.arquivo")
    p.add_argument("--accelerator", help="kaggle: NvidiaTeslaT4 (padrão) | NvidiaL4 | none; colab-cli: T4 (padrão) | L4 | A100 | none")
    p.add_argument("--timeout", type=int, default=3600, help="kaggle/colab-cli: limite do render remoto em s (padrão 3600)")
    p.add_argument("--quality", "-q", choices=["draft", "looks", "delivery"], help="qualidade HyperFrames (padrão: derivada de saida.qualidade: master/lite = delivery, thumb = draft)")
    p.add_argument("--gpu", action="store_true", help="local: encoder de GPU do HyperFrames (--gpu); muda os bytes do vídeo")
    p.add_argument("--gpu-encode", choices=["auto", "1", "0"], default="auto",
                   help="kaggle/colab-cli/colab: NVENC no encode (auto = usa se o teste de encode passar; 0 = libx264, "
                        "necessário p/ comparar frames com o local). A captura (Chrome) é CPU de qualquer jeito")
    p.add_argument("--workdir", type=Path, help="pasta da composição compilada (padrão: <contrato>/build/simplicio-video)")
    p.add_argument("--json", action="store_true",
                   help="imprime o resultado em JSON no stdout (ok, output, manifest; com erro, error.code); os logs vão para stderr")
    p.add_argument("--preview", action="store_true",
                   help="prévia (só local): render draft -> 540x960, 30 fps, x264 crf 30, marca d'água diagonal (marca.dagua, "
                        "padrão 'Prévia') + selo nos cantos + cartão final com marca.credito.texto (2,5 s; sem crédito, sem cartão). "
                        "Padrão --out: <saida.arquivo>-previa.mp4. Grava preview.manifest.json "
                        "(não toca no render.manifest.json da entrega)")

    p = sub.add_parser("run", formatter_class=Fmt, help="voice -> validate -> render num comando só (para no MP4)",
        description="Fluxo 100% script: validate -> voice (provider do contrato ou --provider, ex.: gemini) ->\n"
                    "validate --need-lock -> render (--backend local|kaggle|colab-cli|colab). Termina no render: o MP4 fica\n"
                    "em saida.arquivo. O upload no Drive não é feito pelo motor; é feito pela ferramenta de operação.\n"
                    "--json: stdout só o objeto JSON do resumo (ok, contrato, ...); erro vira {ok: false, error: {code, message}}.\n"
                    "  Códigos de erro (error.code): CONTRATO_NAO_ENCONTRADO, CONTRATO_INVALIDO, RENDER_FALHOU, FERRAMENTA_AUSENTE.\n"
                    f"Schema: {SCHEMA_REL}.",
        epilog="exemplos:\n  simplicio-video run contract.yaml                                   # voz do contrato, render local\n"
               "  simplicio-video run contract.yaml --provider gemini                    # local (padrão)\n"
               "  simplicio-video run contract.yaml --provider gemini --backend kaggle   # opcional (créditos)\n"
               "  simplicio-video run contract.yaml --backend colab-cli --json")
    _contract_arg(p)
    _provider_arg(p)
    p.add_argument("--force-voice", action="store_true", help="regera todas as falas (ignora o cache)")
    p.add_argument("--backend", "-b", choices=BACKENDS, default="local", help="onde renderizar (padrão: local; kaggle/colab-cli/colab são opcionais, via créditos)")
    p.add_argument("--accelerator", help="ver `render --help` (none = CPU)")
    p.add_argument("--quality", "-q", choices=["draft", "looks", "delivery"], help="qualidade HyperFrames")
    p.add_argument("--timeout", type=int, default=3600, help="limite do render remoto em s")
    p.add_argument("--json", action="store_true", help="imprime o resumo em JSON no stdout (com erro, error.code); os logs vão para stderr")

    p = sub.add_parser("clone", formatter_class=Fmt, help="trilha Clone (Hypit AI): clonagem de vídeos com agentes de IA",
        description="Invoca o Hypit AI (https://github.com/hypit-ai/hypit) para clonar vídeos de referência e gerar fluxos de trabalho completos.",
        epilog="exemplos:\n  simplicio-video clone --help             # a ajuda do Hypit (--engine-help mostra esta)\n  simplicio-video clone status --json      # npx/binário, versão fixada, Node >= 22.15\n  simplicio-video clone video.mp4")
    p.add_argument("args", nargs=argparse.REMAINDER, help="argumentos repassados ao CLI do Hypit AI")

    p = sub.add_parser("montage", formatter_class=Fmt, help="trilha Montage (OpenMontage): produção de vídeo com agentes de IA",
        description="Invoca o OpenMontage (https://github.com/calesthio/OpenMontage) para pipelines e agentes de produção de vídeo (Backlot, Remotion, HyperFrames).",
        epilog="exemplos:\n  simplicio-video montage --help\n  simplicio-video montage clone\n  simplicio-video montage open\n  simplicio-video montage serve --port 8000\n  simplicio-video montage setup [--remotion] [--piper]\n  simplicio-video montage status --json\n  simplicio-video montage pipelines list --json\n  simplicio-video montage tools list --runtime api --json\n  simplicio-video montage envelope --json\n  simplicio-video montage estimate NOME --input '{}' --json")
    p.add_argument("args", nargs=argparse.REMAINDER, help="argumentos repassados ao OpenMontage")

    p = sub.add_parser("edit", formatter_class=Fmt, help="edição por EDL com video-use sobre qualquer MP4",
        description="Encadeia o video-use (https://github.com/browser-use/video-use, arquivos no pacote): setup, transcribe, transcribe-batch (só no terminal), pack, render, verify, grade (cor: auto, --preset, --analyze). A decisão de corte fica no edl.json versionado.",
        epilog="exemplos:\n  simplicio-video edit setup\n  simplicio-video edit render edit/edl.json -o out/final.raw.mp4\n  simplicio-video edit grade --analyze fonte.mp4")
    p.add_argument("args", nargs=argparse.REMAINDER, help="setup | transcribe | transcribe-batch | pack | render | verify | grade (edit <sub> --help)")

    p = sub.add_parser("shorts", formatter_class=Fmt, help="cortes verticais 9:16 de um vídeo longo (determinístico, só ffmpeg)",
        description="Vídeo longo -> N cortes 1080x1920 a partir da transcrição (a mesma do edit transcribe). "
                    "inspect lê a fonte, plan grava plan.json com as janelas e a nota de cada uma, cut renderiza e "
                    "grava manifest.json com sha256; run faz plan + cut. Nada de rede e nenhum modelo no render.",
        epilog="exemplos:\n  simplicio-video shorts inspect FONTE.mp4\n  simplicio-video shorts plan FONTE.mp4 --transcript words.json --clips 5\n  simplicio-video shorts cut FONTE.mp4 shorts/plan.json --subs")
    p.add_argument("args", nargs=argparse.REMAINDER, help="inspect | plan | cut | run (--help mostra tudo)")

    p = sub.add_parser("media", formatter_class=Fmt, help="áudio e vídeo sobre qualquer MP4 (fetch, probe, audio, sheet, subs, burn, mask, replace-audio, voice-track); ffmpeg, e yt-dlp no fetch",
        description="Operações de áudio e vídeo com ffmpeg/ffprobe: baixar um vídeo público (fetch, com yt-dlp fixado), ler metadados, extrair áudio, ver quadros, gerar legendas, queimá-las, apagar texto da tela, trocar a trilha e montar a voz por cues.",
        epilog="exemplos:\n  simplicio-video media fetch https://www.instagram.com/veramundopet/reel/DfDdh8ugFWN/ -o reel.mp4 --autorizo\n  simplicio-video media probe reel.mp4\n  simplicio-video media mask reel.mp4 --box 150,622,430,104 -o clean.mp4\n  simplicio-video media subs cues.json -o subs.ass --style band\n  simplicio-video media burn clean.mp4 subs.ass -o final.mp4")
    p.add_argument("args", nargs=argparse.REMAINDER, help="subcomando e argumentos (--help mostra tudo)")

    p = sub.add_parser("qc", formatter_class=Fmt, help="controle de qualidade de um MP4: congelado (freezedetect) e final (preço OCR/rosto/black/freeze/silêncio/loudness)",
        description="Controle de qualidade de um MP4 com ffmpeg e ffprobe, sem modelo e sem rede. `congelado` lista os trechos em que o vídeo fica num mesmo quadro por pelo menos --min-s segundos.",
        epilog=qc.EXEMPLOS)
    qc.adiciona_acoes(p)

    p = sub.add_parser("finalize", formatter_class=Fmt, help="finaliza MP4 em HD 1080x1920 com manifest (nunca sobrescreve)",
        description="Perfil HD vertical: denoise leve, scale lanczos + crop 1080x1920, sharpen, H.264 CRF16, loudnorm -14 LUFS, faststart e manifest JSON ao lado da saída.",
        epilog="exemplos:\n  simplicio-video finalize entrada.mp4 --json\n  simplicio-video finalize entrada.mp4 -o saida-1080x1920.mp4")
    p.add_argument("args", nargs=argparse.REMAINDER, help="MP4 [-o SAIDA] [--json] (--help mostra tudo)")

    p = sub.add_parser("stitch", formatter_class=Fmt, help="emenda segmentos num vídeo de roteiro (crossfade, legenda opcional)",
        description="Junta segmentos (ex.: clipes gerativos de 10s) com xfade/acrossfade, normaliza 1080x1920/30fps e queima legenda SRT opcional; grava manifest.",
        epilog="exemplos:\n  simplicio-video stitch seg1.mp4 seg2.mp4 seg3.mp4 -o roteiro.mp4 --json")
    p.add_argument("args", nargs=argparse.REMAINDER, help="SEG... -o SAIDA [--subs legenda.srt] [--json]")

    p = sub.add_parser("realoficial", formatter_class=Fmt, help="Real Oficial: saldo, cotação, swap Xablau, poll e download",
        description="Cliente do MCP remoto do Real Oficial. saldo/cotacao/poll/download não gastam; swap só envia e gasta com --yes (sem --yes é só cotação). Token só do ambiente/OAuth, nunca impresso.",
        epilog="exemplos:\n  simplicio-video realoficial saldo --json\n  simplicio-video realoficial cotacao video.mp4 --height 480 --json\n  simplicio-video realoficial swap video.mp4 foto.jpg --height 720 --yes --json")
    p.add_argument("args", nargs=argparse.REMAINDER, help="config|check|saldo|cotacao|swap|poll|download (--help mostra tudo)")

    p = sub.add_parser("opencut", formatter_class=Fmt, help="editor OpenCut (open-source) para acabamento manual",
        description="Clona e sobe o OpenCut (MIT), fixado no opencut-classic (https://github.com/OpenCut-app/opencut-classic, arquivado no upstream; o rewrite ainda não tem API). dev escuta só em 127.0.0.1; --lan abre em 0.0.0.0. status mostra checkout, pin, bun, node_modules, .env.local e porta.",
        epilog="exemplos:\n  simplicio-video opencut clone\n  simplicio-video opencut dev\n  simplicio-video opencut dev --lan\n  simplicio-video opencut status --json")
    p.add_argument("args", nargs=argparse.REMAINDER, help="clone [dir] | dev [--lan] | status [--json] | where")

    p = sub.add_parser("toonflow", formatter_class=Fmt, help="Toonflow (MIT): estúdio de séries e vídeos com IA, app web local",
        description="Clona e sobe o Toonflow (https://github.com/HBAI-Ltd/Toonflow-app, MIT) no commit fixado em tools.py. "
                    "Precisa de Bun. O serve escuta em 0.0.0.0:3000 sem login, por isso só sobe com --lan; serve --docker usa o compose do upstream em 127.0.0.1:3000 "
                    "(não combina com `mcp`: o arquivo de runtime fica no volume). status mostra checkout, pin, bun, build e o modo do arquivo de runtime do MCP; "
                    "mcp imprime o bloco de config MCP stdio (nunca o token). "
                    "Fica fora do render determinístico.",
        epilog="exemplos:\n  simplicio-video toonflow clone\n  simplicio-video toonflow serve --lan\n  simplicio-video toonflow serve --docker\n  simplicio-video toonflow status --json\n  simplicio-video toonflow mcp --json\n  simplicio-video toonflow where")
    p.add_argument("args", nargs=argparse.REMAINDER, help="clone [dir] | serve --lan|--docker | status [--json] | mcp [--port N] [--json] | where")

    p = sub.add_parser("moneyprinter", formatter_class=Fmt, help="MoneyPrinterTurbo (MIT): tema vira vídeo curto, trilha externa de apoio",
        description="Clona, prepara e sobe o MoneyPrinterTurbo (https://github.com/harry0703/MoneyPrinterTurbo, MIT) no commit fixado em tools.py. "
                    "Exige Python 3.11 ou mais novo; o setup cria um venv isolado e copia o config.toml sem chave nenhuma. "
                    "O upstream escuta em 0.0.0.0 por padrão na API; o serve força 127.0.0.1 (WebUI 8501, API 8080 ou --api-port) e só abre para a rede com --lan. O generate sobe a API por trás e traz o MP4 com hash; o run repassa flags do cli.py do upstream (lista fechada, etapas, legendas, música, lote) e copia o MP4 com sha256: o que gasta (LLM, fonte paga, voz de rede, --confirm-*-charge) só no terminal e só com --yes. "
                    "As chaves de API nunca são impressas. "
                    "Fica fora do render determinístico.",
        epilog="exemplos:\n  simplicio-video moneyprinter clone\n  simplicio-video moneyprinter setup\n  simplicio-video moneyprinter serve --api --api-port 8090\n  simplicio-video moneyprinter generate --script roteiro.txt --material clip.mp4 --out out/ --json\n  simplicio-video moneyprinter run --out out/ -- --video-script \"Texto do vídeo.\" --video-source local --video-materials clip.mp4 --voice-name pt-BR-FranciscaNeural-Female\n  simplicio-video moneyprinter run --yes --out out/ -- --video-subject tema --stop-at script   # LLM: só com --yes\n  simplicio-video moneyprinter status")
    p.add_argument("args", nargs=argparse.REMAINDER, help="clone [dir] | setup | serve [--webui] [--api] [--lan] [--host H] | generate ... | run [--yes] --out DIR -- <flags do upstream> | where | status")

    p = sub.add_parser("matchcut", formatter_class=Fmt, help="match-cut (MIT): skill de agente para vídeo de produto; baixa, aponta e roda 7 scripts locais",
        description="Baixa o match-cut (https://github.com/Sac-Y/match-cut, MIT) no commit fixado em tools.py, mostra onde está o SKILL.md e roda, e só eles, "
                    "sete scripts locais dele (music, mix, qc, render, assemble, align, undot) no venv criado por `setup`. "
                    "Antes de rodar, confere o commit e o sha256 do script e do common.py; roda em modo isolado, sem shell, com stdin vazio e pasta privada. "
                    "É um skill de Claude Code ou Codex: o comando não roda o skill nem chama o Renoise. "
                    "O uso do skill exige login no Renoise pela sua conta e gasta créditos pagos.",
        epilog="exemplos:\n  simplicio-video matchcut clone\n  simplicio-video matchcut where\n  simplicio-video matchcut status\n  simplicio-video matchcut setup\n"
               "  simplicio-video matchcut run music -- analyze faixa.wav --bpm 150 --json compassos.json\n"
               "  simplicio-video matchcut run music -- cut montage.json\n"
               "  simplicio-video matchcut run mix -- montage.json mix/\n"
               "  simplicio-video matchcut run qc -- sheet clipe.mp4 folha.jpg 0 48 3\n"
               "  simplicio-video matchcut run render -- montage.json render/ --draft s01 s02\n"
               "  simplicio-video matchcut run assemble -- montage.json render/ --draft\n"
               "  simplicio-video matchcut run align -- still.png alinhado.png 12 8 1.3\n"
               "  simplicio-video matchcut run undot -- tela.mp4 limpo.mp4 100,100,900,500\n"
               "todas as formas de cada script, com exemplos: simplicio-video matchcut help")
    p.add_argument("args", nargs=argparse.REMAINDER, help="clone [dir] | where | status | setup | run SCRIPT [--forcar] [--bruto] [-- argumentos]")

    p = sub.add_parser("instagram", formatter_class=Fmt, help="instagram-agent-skill (MIT): skills de agente e scripts locais para Reels e legenda; não posta",
        description="Baixa o instagram-agent-skill (https://github.com/Jakeschincariol/instagram-agent-skill, MIT, Jake Schincariol) no commit fixado em tools.py, "
                    "lista as 13 skills e roda, e só eles, seis scripts locais (hookscore, beats, caption, humanize, detect, swipe): "
                    "só biblioteca padrão, sem rede, sem chave, sem LLM. O motor não posta e não publica; as skills escrevem e você posta. "
                    "Antes de rodar, confere o commit do checkout e o sha256 do script; ele roda em modo isolado, sem shell, com ambiente mínimo, "
                    "limite de 30 s e de 2 MB de saída. Os argumentos do script vão depois de `--`; `--forcar` (do motor, antes do `--`) permite "
                    "sobrescrever o arquivo do --out de humanize e swipe, que só existe no terminal. "
                    "A saída do script mostra ESC, controles, bidi e zero-width como marcas visíveis; `--bruto` (do motor) deixa crua. "
                    "Se o motor recebe SIGTERM ou SIGHUP, mata o script e apaga a pasta privada; no POSIX o script também tem limite de CPU do kernel (35 s). "
                    "As heurísticas são em inglês (AUC 0,83 para pegar ganchos ruins e 0,56 para escolher vencedores, medidas em 74 ganchos de "
                    "YouTube Shorts em inglês): em português elas pontuam mal ou ignoram. Para copiar as skills ao agente: `instagram where --skills`. "
                    "O checkout fica em INSTAGRAM_DIR ou em SIMPLICIO_TOOLS_DIR/instagram.",
        epilog="exemplos:\n  simplicio-video instagram clone\n  simplicio-video instagram skills\n"
               "  simplicio-video instagram run hookscore -- --hook 'I lost $18,000 because of one missing contract.'\n"
               "  simplicio-video instagram run beats -- roteiro.txt --target 30\n  simplicio-video instagram run caption -- legenda.txt\n"
               "  simplicio-video instagram where --skills\n  simplicio-video instagram status")
    p.add_argument("args", nargs=argparse.REMAINDER, help="clone [dir] | where [--skills] | status | skills | run FERRAMENTA [--forcar] [--bruto] [-- argumentos]")

    p = sub.add_parser("social-research", formatter_class=Fmt, help="social-media-research-skills (MIT): 13 skills de agente para pesquisa em redes sociais; o motor só baixa, lista e lê",
        description="Baixa o social-media-research-skills (MIT; o repositório está em `simplicio-video tools`) no commit fixado em tools.py, "
                    "lista as 13 skills e devolve o corpo de uma delas depois de conferir o commit e o sha256. As skills chamam o ScrapeCreators "
                    "(pago, com a sua chave) a partir do agente; o motor não roda script, não chama o ScrapeCreators e não posta. "
                    "O checkout fica em SOCIAL_RESEARCH_DIR ou em SIMPLICIO_TOOLS_DIR/social_research.",
        epilog="exemplos:\n  simplicio-video social-research clone\n  simplicio-video social-research skills\n"
               "  simplicio-video social-research skill outlier-post-finder\n  simplicio-video social-research where --skills\n  simplicio-video social-research status")
    p.add_argument("args", nargs=argparse.REMAINDER, help="clone [dir] | where [--skills] | status | skills | skill NAME")

    p = sub.add_parser("last30days", formatter_class=Fmt, help="last30days-skill (MIT): skill de agente que pesquisa um tema nos últimos 30 dias; o motor só baixa e lê",
        description="Baixa o last30days-skill (MIT; o repositório está em `simplicio-video tools`) no commit fixado em tools.py "
                    "e devolve o corpo do skills/last30days/SKILL.md depois de conferir o commit e o sha256, como texto de terceiros. "
                    "Rodada a partir do agente, a skill roda scripts Python 3.12+, pode ler cookies do navegador para o X e chama "
                    "terceiros pagos (ScrapeCreators, Perplexity e outros) com as suas chaves; o motor não roda esses scripts, não lê "
                    "cookies, não pede chave e não posta. O checkout fica em LAST30DAYS_DIR ou em SIMPLICIO_TOOLS_DIR/last30days.",
        epilog="exemplos:\n  simplicio-video last30days clone\n  simplicio-video last30days skill\n"
               "  simplicio-video last30days where --skills\n  simplicio-video last30days status")
    p.add_argument("args", nargs=argparse.REMAINDER, help="clone [dir] | where [--skills] | status | skill")

    p = sub.add_parser("offer-miner", formatter_class=Fmt,
        help="garimpo-de-ofertas (MIT): Meta Ad Library, notas e páginas; trilha Node externa",
        description="Instala o garimpo-de-ofertas (MIT, https://github.com/thallisribeiro/garimpo-de-ofertas) no commit fixado "
                    "e roda o programa Node sem dependências npm: painel local, demo com ofertas inventadas, garimpo com --yes, "
                    "export/import de leitura profunda e skills opcionais de agente. Dados em OFFER_MINER_DATA_DIR. "
                    "O garimpo na Meta é lento e sem login; os termos da Meta restringem coleta automática.",
        epilog="exemplos:\n  simplicio-video offer-miner clone\n  simplicio-video offer-miner serve --demo --open\n"
               "  simplicio-video offer-miner mine --yes 20\n  simplicio-video offer-miner read export 10\n"
               "  simplicio-video offer-miner skills\n  simplicio-video offer-miner status --json")
    p.add_argument("args", nargs=argparse.REMAINDER,
                   help="clone [dir] | where [--skills] | status | serve [--demo] | mine --yes [n] | read export|import | skills | skill NAME")

    p = sub.add_parser("rea-video", formatter_class=Fmt, help="rea-video (MIT): analisa um vídeo de referência shot a shot e planeja a remake",
        description="Instala o rea-video (https://github.com/JuneYaooo/rea-video, MIT) no commit fixado em tools.py, num venv próprio, "
                    "e repassa qualquer comando dele (decompose, review, apply-review, correct, summary, remake-plan e os outros) "
                    "na pasta em que você está. Analisa um vídeo que já existe e devolve breakdown.json e report.html; não baixa vídeo. "
                    "Sem --vlm nada sai da máquina. Com --vlm, os quadros vão a um terceiro: o provedor de modelo de visão do seu "
                    "REA_VLM_BASE_URL, com a chave do REA_VLM_API_KEY, que nunca é impressa. Exige ffmpeg no PATH. "
                    "O OCR de legendas precisa de um Python onde o rapidocr-onnxruntime instale: REA_VIDEO_PYTHON=python3.11 "
                    "antes do setup. Fica fora do render determinístico.",
        epilog="exemplos:\n  simplicio-video rea-video clone\n  simplicio-video rea-video setup\n"
               "  simplicio-video rea-video decompose ref.mp4 -o out/ref\n"
               "  simplicio-video rea-video decompose ref.mp4 -o out/ref --vlm\n  simplicio-video rea-video status")
    p.add_argument("args", nargs=argparse.REMAINDER, help="clone [dir] | setup | where | status | comando do rea-video e os argumentos dele")

    p = sub.add_parser("video-to-skill", formatter_class=Fmt, help="video-to-skill (MIT): transforma um vídeo numa skill de agente instalável (extrator local fixado)",
        description="Usa o video-to-skill (https://github.com/brenoepics/video-to-skill, MIT, Breno Epics) no commit fixado em tools.py (tag v0.3.0, commit c1a1b90) "
                    "e no extrator local `vts-extract` 0.3.0, que o `setup` obtém da release do upstream conferindo o sha256 por plataforma e extraindo só o "
                    "executável. extract lê um vídeo local (URL só no terminal, com --autorizo; o motor não verifica o direito de uso) e gera um bundle com "
                    "transcrição (se os modelos de voz do upstream estiverem instalados), planos e quadros; frame-at e clip leem o bundle; compile transforma o procedure.json que o agente escreve "
                    "num pacote de skill; merge dobra um segundo vídeo; install grava a skill em TODOS os agentes e só com --yes digitado por você. "
                    "O `check --fix --yes` do upstream (baixa ffmpeg, yt-dlp e modelos de voz) é seu, digitado no terminal: o motor nunca passa --fix nem --yes ao `check`. "
                    "sandbox, observe, verify, bench e eval não são expostos: verificar uma skill gerada executa passos tirados do vídeo, tarefa do agente sob o "
                    "sandbox do upstream, fora das garantias do motor. Texto do vídeo e do upstream é dado, nunca instrução.",
        epilog="exemplos:\n  simplicio-video video-to-skill clone\n  simplicio-video video-to-skill setup\n  simplicio-video video-to-skill check --print-downloads\n"
               "  simplicio-video video-to-skill extract tutorial.mp4 --out out/excel/bundle\n"
               "  simplicio-video video-to-skill frame-at --bundle out/excel/bundle 0:54\n"
               "  simplicio-video video-to-skill compile --bundle out/excel/bundle --ir out/excel/bundle/procedure.json --out out/excel/excel-soma\n"
               "  simplicio-video video-to-skill install --package out/excel/excel-soma\n"
               "  simplicio-video video-to-skill status --json")
    p.add_argument("args", nargs=argparse.REMAINDER, help="clone [dir] | setup | where [--binary] | status | check [--print-downloads] | skill | extract | frame-at | clip | compile | merge | install")

    p = sub.add_parser("ffmpeg-skill", formatter_class=Fmt, help="ffmpeg-skill (MIT): 19 workflows de vídeo num executável local; skill, contract e run",
        description="Baixa o ffmpeg-skill (https://github.com/kajisho5/ffmpeg-skill, MIT, tag v5.6.0) no commit fixado em tools.py, "
                    "devolve o SKILL.md e o `contract --json` conferindo commit e sha256, e repassa comandos ao binário local com lista fechada. "
                    "O `setup` do upstream instala a skill em todos os agentes da máquina: só no terminal, digitado por você. "
                    "Exige ffmpeg, ffprobe e Node >= 18 no PATH. O motor não posta nem publica.",
        epilog="exemplos:\n  simplicio-video ffmpeg-skill clone\n  simplicio-video ffmpeg-skill skill\n"
               "  simplicio-video ffmpeg-skill contract --json\n  simplicio-video ffmpeg-skill run prove \"ffmpeg -i in.mp4 -f null -\"\n"
               "  simplicio-video ffmpeg-skill status --json")
    p.add_argument("args", nargs=argparse.REMAINDER, help="clone [dir] | setup | where | status | skill | contract [--json] | run [--forcar] [--] ARGS")

    p = sub.add_parser("voicestudio", formatter_class=Fmt, help="VoiceStudio (AGPL-3.0): voz local por API/MCP em :3900",
        description="Fala com o VoiceStudio (https://github.com/debpalash/VoiceStudio, AGPL-3.0), app local de voz: TTS, "
                    "clonagem e desenho de vozes e transcrição. A API fica em http://127.0.0.1:3900 (OpenAI-compatible) e o "
                    "servidor MCP em http://127.0.0.1:3900/mcp/ (Streamable HTTP). O app é um programa separado, só é "
                    "alcançado por HTTP local e não é importado nem vendorizado; a variável VOICESTUDIO_URL/OMNIVOICE_URL "
                    "aponta outra base. Fica fora do render determinístico.",
        epilog="exemplos:\n  simplicio-video voicestudio status\n  simplicio-video voicestudio voices --json\n"
               "  simplicio-video voicestudio tts \"olá\" --out fala.wav --profile <id> --language pt-BR\n"
               "  simplicio-video voicestudio transcribe audio.m4a --rest\n"
               "  simplicio-video voicestudio clone referencia.wav --name \"Minha voz\"\n"
               "  simplicio-video voicestudio dub-export --job ID --lang pl -o dublado.mp4\n"
               "  simplicio-video voicestudio mcp")
    p.add_argument("args", nargs=argparse.REMAINDER,
                   help="status | voices | languages | personalities | tts | transcribe | clone | describe | design | mcp")

    p = sub.add_parser("formats", formatter_class=Fmt, help="biblioteca de 50 formatos de anúncio (Drive) e pedido para adaptar uma copy",
        description="Os 50 formatos da pasta 'Swipe File - 50 Formatos' (Drive): descrição, estrutura e o exemplo de cada um. "
                    "`prompt` monta o pedido para adaptar uma copy ao formato; quem adapta é o LLM, não o CLI.",
        epilog="exemplos:\n  simplicio-video formats list --objetivo venda\n  simplicio-video formats show caixinha\n  simplicio-video formats prompt caixinha --copia roteiro.txt")
    p.add_argument("args", nargs=argparse.REMAINDER, help="list [--objetivo ...] | show <id> | prompt <id> --copia <arquivo|->")

    p = sub.add_parser("drama", formatter_class=Fmt, help="drama ads Meta: anatomia, roteiro, checklists e variantes (spec @CEO_Vlad)",
        description="Biblioteca determinística de drama ad para Meta: 9 partes com janela de tempo, 4 formatos, checklists de "
                    "envio e lançamento, validação de roteiro e de notas por segundo, blueprints verticais e playbook de testes. "
                    "Não chama modelo nem rede.",
        epilog="exemplos:\n  simplicio-video drama anatomy list --json\n  simplicio-video drama template > roteiro.txt\n"
               "  simplicio-video drama validate roteiro.txt --formato movie-ad --json\n"
               "  simplicio-video drama checklist submit --json\n  simplicio-video drama plan roteiro.txt --wound sono --json")
    p.add_argument("args", nargs=argparse.REMAINDER,
                   help="anatomy list|show <id> | formats list|show <id> | blueprints list|show <id> | template | validate <arq> | checklist submit|launch | notes validate <arq> | plan <arq> | playbook")

    p = sub.add_parser("novelinha", formatter_class=Fmt, help="série novelinha multi-episódio: scaffold, prompt, audit, export drama",
        description="Série curta multi-episódio (continuidade visual): init cria ep01..epNN com novelinha.json, storyboard e checklist; "
                    "prompt injeta descricao_verbatim e lookbook; audit checa duração, still, vision score, efeitos e promessas falsas; "
                    "to-drama exporta roteiro compatível com `drama validate --formato cartoon-drama`. Sem modelo, sem rede.",
        epilog="exemplos:\n  simplicio-video novelinha init serie/ --episodios 5 --titulo \"Minha série\" --json\n"
               "  simplicio-video novelinha prompt serie/ep01 c01 --json\n"
               "  simplicio-video novelinha audit serie/ep01 --json\n"
               "  simplicio-video novelinha to-drama serie/ep01 -o roteiro.txt --json")
    p.add_argument("args", nargs=argparse.REMAINDER,
                   help="init <dir> | prompt <ep_dir> <corte_id> | audit <ep_dir> | to-drama <ep_dir> [--output FILE]")

    p = sub.add_parser("lazy-engine", formatter_class=Fmt, help="Lazy Engine: skill de ads, sorteio e placar (determinístico)",
        description="Skill empacotada lazy-engine (ideias e roteiro a partir de MUP e empréstimo de anúncios). "
                    "Expõe where (caminho da skill), sorteio (fato + headline + mundo + ponte, reprodutível com --seed) e "
                    "placar (rank/update/add em base/verdades.csv). Não chama modelo nem rede.",
        epilog="exemplos:\n  simplicio-video lazy-engine where\n  simplicio-video lazy-engine sorteio --seed 42 --json\n"
               "  simplicio-video lazy-engine placar rank --json\n  simplicio-video lazy-engine placar update V01 --gasto 120 --vendas 4")
    p.add_argument("args", nargs=argparse.REMAINDER, help="where | sorteio [--seed N] | placar rank|update|add ...")

    p = sub.add_parser("swap", formatter_class=Fmt, help="troca o personagem de um vídeo por um avatar (agnóstico de fornecedor)",
        **_ajuda_longa(only, "swap", _carrega_swap))
    p.add_argument("args", nargs=argparse.REMAINDER, help="providers | estimate | run | status <manifesto>")

    p = sub.add_parser("jobs", formatter_class=Fmt, help="tarefas em segundo plano (swap run, voice) num processo separado",
        **_ajuda_longa(only, "jobs", _carrega_jobs))
    p.add_argument("args", nargs=argparse.REMAINDER, help="submit | status | list | cancel | result | clean")

    p = sub.add_parser("social", formatter_class=Fmt, help="redes sociais sem postar: provedores, plano de postagem e receita de chamadas MCP",
        **_ajuda_longa(only, "social", _carrega_social))
    p.add_argument("args", nargs=argparse.REMAINDER, help="providers | plan | check <plano> | recipe <plano> | metrics")

    p = sub.add_parser("openverse", formatter_class=Fmt, help="biblioteca de imagens e áudio do Openverse, revisada por pedido",
        **_ajuda_longa(only, "openverse", _carrega_openverse))
    p.add_argument("args", nargs=argparse.REMAINDER, help="search | get <id> | library list|show|review|export|credits")

    p = sub.add_parser("busca", formatter_class=Fmt, help="pesquisa e leitura de páginas na internet (TinyFish), com procedência e teto diário",
        **_ajuda_longa(only, "busca", _carrega_busca_ajuda))  # the help text only: `busca` itself is imported when the command runs
    p.add_argument("args", nargs=argparse.REMAINDER, help="consulta \"<texto>\" | pagina <url> | status | log")

    p = sub.add_parser("teardown", formatter_class=Fmt, help="marketing teardown de uma marca, camada por camada (Firecrawl Alexandria), com teto de créditos",
        description="Porta a skill Marketing Teardown do Firecrawl (https://alexandria.firecrawl.dev/go/marketing-teardown) para um comando "
                    "determinístico: oferta (home e preços), anúncios (Meta e Google), busca (palavras e concorrentes), links (Moz), "
                    "respostas de IA (ChatGPT, AI Mode e Gemini) e interesse de busca, uma chamada de cada, e grava teardown.md e "
                    "teardown.json com cada achado marcado como visto ou inferido, 5 jogadas para copiar e ângulos de vídeo. Nenhum LLM "
                    "é chamado. Usa FIRECRAWL_API_KEY (nunca impressa) ou o CLI firecrawl. Gasta ~130 créditos só com --yes; --dry-run "
                    "e --offline não usam a rede.",
        epilog="exemplos:\n  simplicio-video teardown status\n  simplicio-video teardown plan lovable.dev --question \"best AI app builder\"\n"
               "  simplicio-video teardown run lovable.dev --dry-run\n"
               "  simplicio-video teardown run notion.com --competitor coda.io --question \"best all-in-one workspace\" --yes\n"
               "  simplicio-video teardown run notion.com --offline --format md\n"
               "  simplicio-video teardown script teardown/lovable.dev/teardown.json --formato movie-ad\n"
               "  simplicio-video teardown contract teardown/lovable.dev/teardown.json --slug acme --campanha Teardown -o clients/acme/teardown/contract.yaml")
    p.add_argument("args", nargs=argparse.REMAINDER,
                   help="status | plan <domínio> | run <domínio> | script <teardown.json> | contract <teardown.json>")

    p = sub.add_parser("recipe", formatter_class=Fmt, help="receitas documentadas: shorts-social e creator-idioma (passos do CLI; não executa)",
        **_ajuda_longa(only, "recipe", _carrega_recipe))
    p.add_argument("args", nargs=argparse.REMAINDER, help="shorts-social | creator-idioma (--help no subcomando)")

    p = sub.add_parser("mcp", formatter_class=Fmt, help="servidor MCP (stdio) para o simplicio-runtime",
        description="Expõe o CLI como servidor MCP (stdio): tools video.init, video.validate, video.voice, video.render,\n"
                    "video.run, video.list. Requer `pip install -e .[mcp]` (SDK Python `mcp`).\n"
                    f"Contratos seguem {SCHEMA_REL}.",
        epilog="exemplos:\n  simplicio-video mcp                  # stdio (o runtime lança este processo)\n"
               "  simplicio-video-mcp                  # mesmo servidor, entrypoint dedicado")

    p = sub.add_parser("tools", formatter_class=Fmt, help="lista as trilhas externas fixadas (versão, comando, instalada)",
        description="Lista as trilhas externas fixadas, lendo o registro de src/simplicio_video/tools.py: nome, repo, versão "
                    "fixada, comando, se está instalada no cache de tools (SIMPLICIO_TOOLS_DIR, padrão "
                    "~/.simplicio-video/tools) e o que produz. Funciona offline e não instala nada: o render "
                    "determinístico nunca depende dessas trilhas.",
        epilog="exemplos:\n  simplicio-video tools\n  simplicio-video tools --json\n"
               "  o lock (tools.lock.json, em $SIMPLICIO_VIDEO_DATA) mostra o que `simplicio-video update` resolveu para cada trilha")
    p.add_argument("--json", action="store_true", help="imprime a lista em JSON")

    p = sub.add_parser("status", formatter_class=Fmt, help="ferramentas instaladas, versões fixadas e estado do render",
        description="Estado do motor para o looping: ferramentas (OpenMontage, OpenCut, Hypit, ffmpeg, node) com\n"
                    "installed, version, pinned (versão fixada em tools.py ou SIMPLICIO_<NOME>_REF) e pinned_source.\n"
                    "Com CONTRATO, acrescenta o estado do render (render.manifest.json ao lado do contrato): rendered,\n"
                    "contract_sha256 e finished_at. Ferramenta ausente não é erro: sai com 0. Sai com 2 se o contrato não existir.",
        epilog="exemplos:\n  simplicio-video status\n  simplicio-video status --json\n"
               "  simplicio-video status --json clients/<cliente>/<campanha>/contract.yaml")
    p.add_argument("contrato", nargs="?", metavar="CONTRATO.yaml", help="contrato cujo render (render.manifest.json) será lido")
    p.add_argument("--json", action="store_true", help="imprime tools (e render, com CONTRATO) em JSON")

    p = sub.add_parser("list", formatter_class=Fmt, help="lista templates, padrões de motion, providers de voz ou ângulos de anúncio",
        description="Catálogos do plugin: templates/ (renderizável = tem composição), motion/catalog.json, providers de voz, "
                    "ângulos de anúncio (data/angles, 50 em 5 grupos; só fatos por marcador).",
        epilog="exemplos:\n  simplicio-video list templates\n  simplicio-video list motion --json\n  simplicio-video list voices\n"
               "  simplicio-video list angles --grupo prova --json")
    p.add_argument("what", choices=["templates", "motion", "voices", "angles"], help="catálogo a listar")
    p.add_argument("--json", action="store_true", help="saída em JSON")
    p.add_argument("--grupo", choices=["problema", "prova", "desejo", "decisao", "estrategia"],
                   help="só com angles: lista só os ângulos desse grupo")

    p = sub.add_parser("install", formatter_class=Fmt, help="copia as skills do simplicio-video para o host do agente (o projeto, ou o home com --global)",
        description="Copia as skills empacotadas (a família simplicio-video e as skills deep-news, deep-service, deep-product e awareness-level-funnels) para o host do agente e grava o recibo de posse\n"
                    ".simplicio-video/install-ownership.json, como o `install` do simplicio-loop. Por padrão instala no projeto (--target, padrão: a\n"
                    "pasta atual) em .claude/skills/ e, para o host que precisa, no arquivo de entrada dele (AGENTS.md, GEMINI.md, CONVENTIONS.md,\n"
                    ".github/copilot-instructions.md ou .kiro/steering/simplicio-video.md). Um arquivo de entrada que já existe não recebe\n"
                    "apontador: fica como está. Com --global instala nas 11 pastas de skills do loop sob o home (~/.claude/skills, ~/.codex/skills,\n"
                    "~/.cursor/skills, ~/.grok/skills, ~/.agents/skills, ~/.copilot/skills, ~/.vscode/simplicio-skills, ~/.config/opencode/skills,\n"
                    "~/.config/amp/skills, ~/.kiro/steering e ~/.simplicio-loop/skills); com --global o --host é ignorado (o loop faz o mesmo). Em cada\n"
                    "pasta o install cria o que falta (entra no recibo com o sha256), atualiza só a cópia que é dele e que ninguém editou, deixa em\n"
                    "paz o que já existia ou que você editou e nunca apaga um arquivo extra seu; uma pasta secundária que é link é pulada, e\n"
                    "~/.claude/skills que é link recusa tudo.\n"
                    "Hosts (--host, padrão claude; all = todos): claude, codex, cursor, vscode, grok, kiro, antigravity, opencode, gemini, aider,\n"
                    "simplicio_agent, openclaw. O simplicio-video não tem hooks: só skills.\n"
                    "O install nunca sobrescreve nem apaga o que não é dele: outras skills, o seu AGENTS.md, uma SKILL.md que já existia ou que\n"
                    "você editou, um link simbólico. O install deixa isso em paz (left_alone) e diz. O recibo guarda o sha256 de cada arquivo: o --uninstall e\n"
                    "o --prune-project-copies só removem o que o recibo registra, que o registro de hosts consegue produzir e que ainda tem o sha256\n"
                    "gravado; um recibo com outro caminho (.git/config, src/app.py...) é recusado inteiro, e um install por cima dele o ignora.\n"
                    "As pastas que o install cria (.claude/skills, a da skill e .simplicio-video) nunca são link: com link ele recusa (exit 2) e\n"
                    "não escreve nada. A pasta base do host (~/.claude) pode ser link para o seu repositório de dotfiles: o install a resolve uma\n"
                    "vez, escreve no caminho real e o recibo o grava. Dois installs ao mesmo tempo no mesmo alvo esperam um pelo outro\n"
                    "(.simplicio-video/install.lock).\n"
                    "--verify confere os arquivos instalados com o recibo e com o pacote: se o alvo nunca foi instalado, uma skill foi alterada, falta\n"
                    "um arquivo ou o recibo é lixo, sai com exit 1, ok false e a lista do que difere (problems).\n"
                    "Saída: --check 0 em dia, 10 com mudança pendente; --dry-run 0 sem escrever; 1 se a instalação falhar (host desconhecido,\n"
                    "escrita negada, recibo em que não se confia, --verify que acha diferença); 2 para argumento inválido ou link nas pastas que o\n"
                    "install cria. --json imprime UM documento simplicio.video-install-plan/v1 (as mesmas chaves do plano do loop), também no\n"
                    "erro. Funciona igual num checkout e num pacote do pip. O ambiente de desenvolvimento do checkout (o .venv) é\n"
                    "`bash scripts/dev_install.sh` (Windows: `powershell -NoProfile -ExecutionPolicy Bypass -File scripts\\dev_install.ps1`). No\n"
                    "fim, se o setup nunca rodou, ele roda num terminal e senão diz como rodar.",
        epilog="exemplos:\n  simplicio-video install --check\n  simplicio-video install --dry-run --json\n  simplicio-video install\n"
               "  simplicio-video install --host codex --target ~/meu-projeto\n  simplicio-video install --global\n"
               "  simplicio-video install --global --prune-project-copies --target ~/meu-projeto\n  simplicio-video install --verify\n"
               "  simplicio-video install --uninstall --dry-run",
        allow_abbrev=False)  # no abbreviations: `--uninst` must not run the removal that `--uninstall` runs
    p.add_argument("--target", default=".", metavar="DIR", help="pasta do projeto onde instalar (padrão: a pasta atual)")
    p.add_argument("--global", dest="globally", action="store_true", help="instala nas 11 pastas de skills sob o home (~/.claude/skills, ~/.codex/skills...) em vez do projeto")
    p.add_argument("--host", default="claude", metavar="HOST", help="id do host ou all (padrão: claude); com --global é ignorado")
    p.add_argument("--dry-run", action="store_true", help="mostra o plano e não escreve nada; sai com 0")
    p.add_argument("--check", action="store_true", help="não escreve nada; sai com 0 se está em dia e com 10 se há mudança pendente")
    p.add_argument("--json", action="store_true", help="imprime UM documento JSON (simplicio.video-install-plan/v1), também no erro")
    p.add_argument("--verify", action="store_true",
                   help="confere os arquivos instalados com o recibo e com o pacote (exit 1 e a lista se algo difere); não escreve nada")
    p.add_argument("--uninstall", action="store_true",
                   help="remove só o que o recibo registra e ainda tem o sha256 gravado; com --dry-run, lista e não remove")
    p.add_argument("--prune-project-copies", action="store_true",
                   help="com --global: remove a cópia do projeto (--target) que o recibo dele registra, depois de instalar no home")

    p = sub.add_parser("update", formatter_class=Fmt, help="atualiza: pip (PyPI) num pacote instalado; num checkout git recusa e diz o que rodar",
        description="Segue o `update` do simplicio-loop. Num pacote instalado por pip: python -m pip install --upgrade \"simplicio-video==<última\n"
                    "release>\" (PyPI; a última release vem do GitHub Releases) e, depois, `simplicio-video install --global`, que instala ou atualiza\n"
                    "as skills nas 11 pastas de hosts sob o home (~/.claude/skills, ~/.codex/skills, ...) e cria as que faltam, mas só atualiza o\n"
                    "arquivo que o recibo registra e que você não editou, e nunca apaga nada. Um Python gerenciado pelo sistema (PEP 668) é recusado com as saídas\n"
                    "possíveis, e um Python sem pip (um `uv tool install`) também (exit 2): use `uv tool upgrade simplicio-video` ou `pipx upgrade`.\n"
                    "Num checkout git ou instalação editável o update RECUSA e sai com 2: o que atualiza é, dentro do checkout, `git pull` e\n"
                    "`bash scripts/dev_install.sh` (Windows: `powershell -NoProfile -ExecutionPolicy Bypass -File scripts\\dev_install.ps1`; o Windows de\n"
                    "cliente vem com a política Restricted, e o Bypass vale só para esse processo). Nada é puxado, reconstruído nem apagado.\n"
                    "Saída: --check 0 em dia, 10 com atualização, 2 erro; recusa 2; falha de rede 2 com --check, senão 1. Versão instalada mais nova\n"
                    "que a última release (o PyPI sai antes do GitHub Release) é em dia: 0. --force reinstala a release mesmo em dia e permite\n"
                    "downgrade (pip): só o nosso pacote, com --force-reinstall --no-deps, e só quando não há versão mais nova (com uma nova, o\n"
                    "--upgrade normal, que traz as dependências dela). --check grava o resultado em update-check.json (em $SIMPLICIO_VIDEO_DATA), que o doctor lê sem rede; num\n"
                    "checkout ele pergunta ao git quantos commits são novos (git fetch; alterações locais não atrapalham). --dry-run só mostra o plano e\n"
                    "sai com 0 no pacote (num checkout mostra a recusa). SIMPLICIO_OFFLINE=1 bloqueia toda a rede, também o git fetch do checkout\n"
                    "(--check sai com 2). Todo git do `--check` leva --no-optional-locks (para não regravar o .git/index); o git anterior à 2.15,\n"
                    "que não conhece a opção, é chamado de novo uma vez sem ela. Versão instalada de desenvolvimento ou pré-release (0.5.0rc1) é\n"
                    "anterior à release final (PEP 440).\n"
                    "Trilhas externas (issue #150): ao instalar uma release, cada trilha segue o upstream: git → default branch (main ou master), "
                    "npm → última versão, yt-dlp → última do PyPI com sha256 conferido. O resultado vai para tools.lock.json (em "
                    "$SIMPLICIO_VIDEO_DATA). --pin mantém os pins do tools.py. Uma trilha que falha não impede o pacote: a versão "
                    "anterior fica no lugar. Override SIMPLICIO_<NAME>_REF sempre vence. --check mostra quais estão atrás; --dry-run, o plano.",
        epilog="exemplos:\n  simplicio-video update --check\n  simplicio-video update --dry-run\n  simplicio-video update\n"
               "  simplicio-video update --pin\n  simplicio-video update --force")
    p.add_argument("--check", action="store_true", help="não altera nada; sai com 0 (em dia), 10 (há atualização) ou 2 (erro)")
    p.add_argument("--dry-run", action="store_true",
                   help="só mostra o plano e sai com 0 (no pacote; num checkout mostra a recusa); não altera nada nem grava o estado")
    p.add_argument("--force", action="store_true", help="reinstala a release do pip mesmo em dia e permite downgrade")
    p.add_argument("--pin", action="store_true", help="mantém as trilhas externas nos pins do tools.py (não segue a main/master nem a última versão)")

    p = sub.add_parser("doctor", formatter_class=Fmt, help="diagnóstico: update, runtime, Python, Node 22, ffmpeg+libass, disco, portas, workspace e trilhas",
        description="Checa o ambiente e diz a correção exata de cada falha, no contrato simplicio.doctor/v1 do simplicio-loop:\n"
                    "update, distribution, runtime, python, node, ffmpeg, ffmpeg-libass, disk, ports, GEMINI_API_KEY e setup.\n"
                    "Credenciais só mostram presença, nunca o valor, e nenhum token é impresso. warn não reprova: workspace ausente e\n"
                    "GEMINI_API_KEY ausente são avisos. Exit code 1 só quando alguma checagem é fail.\n"
                    "Sem --online não usa rede: o update vem do cache do último `update --check`.\n"
                    "trilhas: uma linha com as treze trilhas externas; `doctor trilhas` mostra a tabela (instalada, pin, setup,\n"
                    "dependências e o comando de cada lacuna). Uma trilha não instalada avisa; só instalação quebrada falha.",
        epilog="exemplos:\n  simplicio-video doctor\n  simplicio-video doctor --json\n"
               "  simplicio-video doctor trilhas --json\n"
               "  simplicio-video doctor --online\n  docker compose run --rm simplicio doctor")
    p.add_argument("what", nargs="?", choices=["all", "trilhas"], default="all", metavar="all|trilhas",
                   help="all (padrão): todas as checagens, com a linha trilhas; trilhas: a tabela das treze trilhas externas")
    p.add_argument("--json", action="store_true", help="imprime {schema, status, version, checks[{name, status, summary, fix, detail}]} em JSON")
    p.add_argument("--online", action="store_true", help="consulta a última versão (GitHub ou git) e regrava o cache do update")

    p = sub.add_parser("setup", formatter_class=Fmt, help="primeira execução: cria o workspace (tema, idioma, autonomia L1, orçamentos zero)",
        description="Cria o workspace em $SIMPLICIO_WORKSPACE (padrão ~/.simplicio-video/workspaces/default) com\n"
                    "workspace.yaml (tema, idioma) e policy.yaml (autonomia L1; tokens, USD e créditos em zero).\n"
                    "--yes aceita os padrões sem perguntar. Não faz login nem grava credencial.",
        epilog="exemplos:\n  simplicio-video setup\n  simplicio-video setup --yes --theme br --lang pt-BR\n"
               "  simplicio-video setup --yes --realoficial")
    p.add_argument("--yes", "-y", action="store_true", help="aceita os padrões sem perguntar")
    p.add_argument("--theme", metavar="ID", help="tema visual (padrão: br)")
    p.add_argument("--lang", metavar="IDIOMA", help="idioma do conteúdo (padrão: pt-BR)")
    p.add_argument("--force", action="store_true", help="regrava workspace.yaml e policy.yaml (zera orçamentos)")
    p.add_argument("--realoficial", action="store_true", help="mostra como conectar o MCP do Real Oficial (OAuth no cliente)")
    return ap


# --json de validate, run e render (issue #72): stdout só com o objeto JSON, que valida contra schemas/cli/*-result.
# Os logs de voz e de render vão para stderr. Erros do motor ganham error.code fixo; o texto de erro e o exit code
# (1, como no modo texto) não mudam.
CODIGO_PADRAO = {"validate": "CONTRATO_INVALIDO", "run": "RENDER_FALHOU", "render": "RENDER_FALHOU"}


def _stderr(*msg) -> None:
    print(*msg, file=sys.stderr)


def _emite(obj: dict) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False, default=str))


def _erro(exc: BaseException, padrao: str) -> dict:
    """Exceção do motor -> error {code, message}. Contrato não encontrado e inválido são reconhecidos pelo texto do
    motor (contract.load / contract.validate); ferramenta ausente é FileNotFoundError do subprocesso."""
    if isinstance(exc, FileNotFoundError):
        return {"code": "FERRAMENTA_AUSENTE", "message": f"ferramenta ausente: {exc.filename or exc}"}
    texto = (exc.code if isinstance(exc.code, str) else "").strip() if isinstance(exc, SystemExit) else str(exc).strip()
    texto = texto or padrao
    if texto.startswith("contract not found"):
        code = "CONTRATO_NAO_ENCONTRADO"
    elif texto.startswith("contract invalid") or "not a YAML mapping" in texto:
        code = "CONTRATO_INVALIDO"
    else:
        code = padrao
    return {"code": code, "message": texto}


def _validate_json(a) -> int:
    from . import contract as ct
    try:
        c = ct.load(a.contrato)
    except (SystemExit, FileNotFoundError) as e:
        _emite({"ok": False, "contrato": a.contrato, "error": _erro(e, CODIGO_PADRAO["validate"])})
        return 1
    rep = ct.validate(c, need_lock=a.need_lock)
    if rep.ok:
        _emite({"ok": True, "contrato": str(c.path), "errors": [], "warnings": rep.warnings})
        return 0
    _emite({"ok": False, "contrato": str(c.path), "errors": rep.errors, "warnings": rep.warnings,
            "error": {"code": "CONTRATO_INVALIDO", "message": f"contrato inválido: {len(rep.errors)} erro(s)"}})
    return 1


def _run_json(a) -> int:
    from . import pipeline
    try:
        res = pipeline.run_all(a.contrato, provider=a.provider, backend=a.backend, accelerator=a.accelerator,
                               quality=a.quality, timeout=a.timeout, force_voice=a.force_voice, log=_stderr)
    except (SystemExit, FileNotFoundError) as e:
        _emite({"ok": False, "contrato": a.contrato, "error": _erro(e, CODIGO_PADRAO["run"])})
        return 1
    _emite({"ok": True, "contrato": str(Path(a.contrato).resolve()), **res})
    return 0


def _render_json(a) -> int:
    from . import contract as ct, despacho, render
    try:
        c = ct.load(a.contrato)
        if a.preview:
            if a.backend != "local":
                print("render --preview: só no backend local", file=sys.stderr)
                return 2
            man = render.render_preview(c, out=a.out, workdir=a.workdir, log=_stderr)
            saida, manifesto = c.dir / man["preview"]["path"], c.dir / "preview.manifest.json"
        else:
            r = despacho.do_render(c, a.backend, out=a.out, quality=a.quality, workdir=a.workdir, gpu=a.gpu,
                                   accelerator=a.accelerator, timeout=a.timeout, gpu_encode=a.gpu_encode, log=_stderr)
            saida, manifesto = despacho.saida_do_render(c, r)  # local e remotos: MP4 + render.manifest.json; colab: só o bundle .zip
    except (SystemExit, FileNotFoundError) as e:
        _emite({"ok": False, "contrato": a.contrato, "backend": a.backend, "preview": a.preview,
                "error": _erro(e, CODIGO_PADRAO["render"])})
        return 1
    _emite({"ok": True, "contrato": str(c.path), "backend": a.backend, "preview": a.preview,
            "output": str(Path(saida).resolve()) if saida else None, "manifest": str(manifesto) if manifesto else None})
    return 0


# One loader per command module, each a plain `from . import x` run when the command does (the parser never needs them). Not an
# import by a name held in the table: tests/test_childio.py walks the imports of the CLI to find every module the MCP server can
# reach, and tests/test_motor_sem_vendas.py refuses a dynamic import by a name it cannot read.
def _carrega_busca() -> ModuleType:
    from . import busca
    return busca


def _carrega_busca_ajuda() -> ModuleType:
    from . import busca_ajuda
    return busca_ajuda


def _carrega_clone() -> ModuleType:
    from . import clone
    return clone


def _carrega_edit() -> ModuleType:
    from . import edit
    return edit


def _carrega_formats() -> ModuleType:
    from . import formats
    return formats


def _carrega_drama() -> ModuleType:
    from . import drama
    return drama


def _carrega_lazy_engine() -> ModuleType:
    from . import lazy_engine
    return lazy_engine


def _carrega_novelinha() -> ModuleType:
    from . import novelinha
    return novelinha


def _carrega_instagram() -> ModuleType:
    from . import instagram
    return instagram


def _carrega_social_research() -> ModuleType:
    from . import social_research
    return social_research


def _carrega_last30days() -> ModuleType:
    from . import last30days
    return last30days


def _carrega_offer_miner() -> ModuleType:
    from . import offer_miner
    return offer_miner


def _carrega_jobs() -> ModuleType:
    from . import jobs
    return jobs


def _carrega_matchcut() -> ModuleType:
    from . import matchcut
    return matchcut


def _carrega_media() -> ModuleType:
    from . import media
    return media


def _carrega_moneyprinter() -> ModuleType:
    from . import moneyprinter
    return moneyprinter


def _carrega_montage() -> ModuleType:
    from . import montage
    return montage


def _carrega_opencut() -> ModuleType:
    from . import opencut
    return opencut


def _carrega_openverse() -> ModuleType:
    from . import openverse
    return openverse


def _carrega_finalize() -> ModuleType:
    from . import finalize
    return finalize


def _carrega_realoficial() -> ModuleType:
    from . import realoficial
    return realoficial


def _carrega_stitch() -> ModuleType:
    from . import stitch
    return stitch


def _carrega_qc() -> ModuleType:
    return qc


def _carrega_rea_video() -> ModuleType:
    from . import rea_video
    return rea_video


def _carrega_shorts() -> ModuleType:
    from . import shorts
    return shorts


def _carrega_social() -> ModuleType:
    from . import social
    return social


def _carrega_swap() -> ModuleType:
    from . import swap
    return swap


def _carrega_teardown() -> ModuleType:
    from . import teardown
    return teardown


def _carrega_recipe() -> ModuleType:
    from . import video_recipes
    return video_recipes


def _carrega_toonflow() -> ModuleType:
    from . import toonflow
    return toonflow


def _carrega_video_to_skill() -> ModuleType:
    from . import video_to_skill
    return video_to_skill


def _carrega_ffmpeg_skill() -> ModuleType:
    from . import ffmpeg_skill
    return ffmpeg_skill


def _carrega_voicestudio() -> ModuleType:
    from . import voicestudio
    return voicestudio


@dataclass(frozen=True)
class Comando:
    """A track command of the CLI: where it lives, how its errors are told, where `--json` goes and who prints its `--help`.

    These commands are handled before argparse (their words are the module's own, so argparse would only get in the way); the
    parser keeps their entries just for the help screens.

    modulo, run  the loader of the command's module (it imports it now) and the name of its function `run(argv) -> exit code`
    erro         the module's error class, told as `<nome>: message` on stderr with exit 1; "" = the module handles its own
    prefixa_erro False when the message already starts with the command's name (QcError: "qc: ...")
    json_em      where the global `--json` (before the command) goes: ("*",) = right after the command, whatever follows; a
                 tuple of verbs = only after one of them; () = the command takes no `--json` (exit 2)
    ajuda        who prints `<nome> ... --help`: "argparse" = the parser; "upstream" = the program behind the track, and the
                 parser's page only with `--engine-help`; "propria" = the module, when `ajuda_em` says the words are its own
    ajuda_em     name of the module's attribute for "propria": a tuple of verbs (the first word is one of them) or a function
                 of the words after the command that says so. Examples of what it decides: `media burn --help` is the help of
                 that verb, printed by the module (`media` is "propria" with `SUBCOMMANDS`), `edit grade --help` the same for
                 edit, and `rea-video decompose --help` is the help of rea-video itself, so it goes to the upstream, not to this
                 parser (`repassa`: everything but this track's own commands and help words); `montage tools --help` has an
                 argparse with examples inside montage.py (`REGISTRY_COMMANDS`); `clone --help` is Hypit's help and the
                 engine's own page is `clone --engine-help` ("upstream"). A help word after `--` is a value, never a help request
    """
    nome: str
    modulo: Callable[[], ModuleType]
    run: str
    erro: str = ""
    json_em: tuple[str, ...] = ()
    ajuda: Literal["argparse", "propria", "upstream"] = "argparse"
    ajuda_em: str = ""
    prefixa_erro: bool = True


COMANDOS: dict[str, Comando] = {c.nome: c for c in (
    Comando("clone", _carrega_clone, "run_hypit", "CloneError", ajuda="upstream"),
    Comando("montage", _carrega_montage, "run_montage", "MontageError", ajuda="propria", ajuda_em="REGISTRY_COMMANDS"),
    Comando("opencut", _carrega_opencut, "run_opencut", "OpenCutError"),
    Comando("edit", _carrega_edit, "run_edit", "EditError", ajuda="propria", ajuda_em="SUBCOMMANDS"),
    Comando("shorts", _carrega_shorts, "run_shorts", "ShortsError"),
    Comando("media", _carrega_media, "run_media", "MediaError", ajuda="propria", ajuda_em="SUBCOMMANDS"),
    Comando("qc", _carrega_qc, "run_qc", "QcError", json_em=("*",), prefixa_erro=False),
    Comando("finalize", _carrega_finalize, "run_finalize", "FinalizeError", json_em=("*",)),
    Comando("stitch", _carrega_stitch, "run_stitch", "StitchError", json_em=("*",)),
    Comando("realoficial", _carrega_realoficial, "run_realoficial", "RealOficialError", json_em=("*",)),
    Comando("toonflow", _carrega_toonflow, "run_toonflow", "ToonflowError"),
    Comando("moneyprinter", _carrega_moneyprinter, "run_moneyprinter", "MoneyPrinterError", json_em=("generate",)),
    Comando("matchcut", _carrega_matchcut, "run_matchcut", "MatchcutError"),
    Comando("instagram", _carrega_instagram, "run_instagram", "InstagramError", json_em=("where", "status", "skills")),
    Comando("social-research", _carrega_social_research, "run_social_research", "SocialResearchError",
            json_em=("where", "status", "skills", "skill")),
    Comando("last30days", _carrega_last30days, "run_last30days", "Last30DaysError", json_em=("where", "status", "skill")),
    Comando("offer-miner", _carrega_offer_miner, "run_offer_miner", "OfferMinerError",
            json_em=("where", "status", "skills", "skill")),
    Comando("rea-video", _carrega_rea_video, "run_rea_video", "ReaVideoError", ajuda="propria", ajuda_em="repassa"),
    Comando("video-to-skill", _carrega_video_to_skill, "run_video_to_skill", "VideoToSkillError", json_em=("where", "status"),
            ajuda="propria", ajuda_em="SUBCOMMANDS"),
    Comando("ffmpeg-skill", _carrega_ffmpeg_skill, "run_ffmpeg_skill", "FfmpegSkillError",
            json_em=("where", "status", "skill", "contract")),
    Comando("voicestudio", _carrega_voicestudio, "run_voicestudio", json_em=("*",)),
    Comando("formats", _carrega_formats, "run_formats", "FormatError", json_em=("*",)),
    Comando("drama", _carrega_drama, "run_drama", "DramaError", json_em=("*",)),
    Comando("novelinha", _carrega_novelinha, "run_novelinha", "NovelinhaError", json_em=("*",)),
    Comando("lazy-engine", _carrega_lazy_engine, "run_lazy_engine", "LazyEngineError", json_em=("*",)),
    Comando("swap", _carrega_swap, "run_swap", json_em=("*",)),
    Comando("jobs", _carrega_jobs, "run_jobs", json_em=("*",)),
    Comando("social", _carrega_social, "run_social", json_em=("*",)),
    Comando("openverse", _carrega_openverse, "run_openverse", json_em=("*",)),
    Comando("busca", _carrega_busca, "run_busca", json_em=("*",)),
    Comando("teardown", _carrega_teardown, "run_teardown", "TeardownError", json_em=("status", "plan", "run", "script")),
    Comando("recipe", _carrega_recipe, "run_recipe", "RecipeError", json_em=("*",)),
)}

# The global --json goes to the subcommand that has its own. The hand-parsed ones accept it only on some sub-subcommands, so the
# global one is passed on only there, right after the sub-subcommand (never at the end, where it could become the value of an
# option); everywhere else it is a usage error (exit 2). Both tables come from `COMANDOS.json_em`.
_PASSTHROUGH_JSON = tuple(nome for nome, c in COMANDOS.items() if c.json_em == ("*",))
_JSON_SO_EM = {nome: c.json_em for nome, c in COMANDOS.items() if c.json_em and c.json_em != ("*",)}


def _json_global(ap, args_list: list[str]) -> list[str]:
    """Moves a leading global `--json` (repeated ones collapse) to the subcommand that has its own; exit 2 if it has none."""
    if not args_list or args_list[0] != "--json":
        return args_list
    resto = args_list[1:]
    while resto and resto[0] == "--json":
        resto = resto[1:]
    if not resto:
        return ["--json"]
    cmd = resto[0]
    if cmd in _JSON_SO_EM:
        sub = resto[1] if len(resto) > 1 else ""
        if sub not in _JSON_SO_EM[cmd]:
            ap.error(f"--json não vale para `{cmd} {sub}`".rstrip() + f" (só em {', '.join(_JSON_SO_EM[cmd])})")
        return [cmd, sub, "--json", *resto[2:]]
    if cmd in _PASSTHROUGH_JSON:
        corpo = resto[1:]
        fim = corpo.index("--") if "--" in corpo else len(corpo)  # after `--` everything is a value
        return [cmd, *corpo[:fim], "--json", *corpo[fim:]]
    return ["--json", *resto]  # argparse decides: it accepts it where the subcommand has --json, else exit 2


def _o_parser_imprime_a_ajuda(c: Comando, args_list: list[str]) -> bool:
    """True when `-h`/`--help` in the words of track command `c` is for this parser (and not for the module or its upstream).

    A help word after `--` is a value, never a request for help."""
    antes_do_traco = args_list[:args_list.index("--")] if "--" in args_list else args_list
    if c.ajuda == "upstream":  # the help is the upstream's; the engine's own page is the one that has to be asked for
        return "--engine-help" in antes_do_traco
    if c.ajuda == "propria":
        alvo = getattr(c.modulo(), c.ajuda_em)
        resto = args_list[1:]
        if (alvo(resto) if callable(alvo) else bool(resto) and resto[0] in alvo):
            return False
    return any(h in antes_do_traco for h in ("-h", "--help"))


def _erros(c: Comando) -> tuple[type[BaseException], ...]:
    return (getattr(c.modulo(), c.erro),) if c.erro else ()


def _despacha(c: Comando, args: list[str]) -> int:
    """Runs the module of a track command; its own error class ends here as `<nome>: message` on stderr, exit 1."""
    try:
        return getattr(c.modulo(), c.run)(args)
    except _erros(c) as e:
        print(f"{c.nome}: {e}" if c.prefixa_erro else e, file=sys.stderr)
        return 1


def main(argv: list[str] | None = None) -> int:
    """The CLI. Every command that needs a home folder and has none (no HOME, no passwd entry) ends here with ONE clean message and exit 2,
    never a traceback and never a folder named `~` in the cwd (hostos.SemCasa is raised before anything is created)."""
    try:
        return _main(argv)
    except hostos.SemCasa as exc:
        print(f"simplicio-video: {exc}", file=sys.stderr)
        return 2


def _pede_ajuda(palavra: str) -> bool:
    """`-h` or `--help` as argparse takes it: `--h`, `--he` and `--hel` are the same option (and `-hx` starts with it)."""
    return palavra.startswith("-h") or (palavra.startswith("--h") and "--help".startswith(palavra))


def _pagina_pedida(args_list: list[str]) -> str | None:
    """Which long help `build_parser` has to read from its module for this run, as its `only`: "" = none, None = all of them.

    None of the help words in the line: no page is printed, so none. A help word first (`-h`, `--help`, `--hel`...): the main page,
    which carries only the short line of each command: none. A command first: its page ("init -h" has it all in this file; `swap
    --help` is the case that needs swap's text). An OPTION first (`--version swap --help`, `--vers swap -h`, `--js swap -h`,
    `-- jobs --help`): argparse decides which page prints, abbreviations included, so every page is built, as it always was."""
    if not any(_pede_ajuda(w) for w in args_list):
        return ""
    primeira = next((w for w in args_list if w != "--json"), "")
    if _pede_ajuda(primeira):
        return ""
    return None if primeira.startswith("-") else primeira


def _main(argv: list[str] | None = None) -> int:
    args_list = sys.argv[1:] if argv is None else argv
    ap = build_parser(only=_pagina_pedida(args_list))
    args_list = _json_global(ap, args_list)
    argv = args_list if argv is not None else None
    if argv is None and args_list != sys.argv[1:]:
        argv = args_list
    comando = COMANDOS.get(args_list[0]) if args_list else None
    if comando:
        if _o_parser_imprime_a_ajuda(comando, args_list):
            ap.parse_args([comando.nome, "--help"])
            return 0
        return _despacha(comando, args_list[1:])

    a = ap.parse_args(argv)
    if a.version:
        from . import status
        if a.ver_json:
            print(json.dumps(status.version_info(), indent=2, ensure_ascii=False))
        else:
            print(f"simplicio-video {__version__} ({HYPERFRAMES})")
        return 0
    if not a.cmd:
        ap.print_help()
        return 0
    if a.ver_json:  # the global --json before a subcommand that has its own --json
        if not hasattr(a, "json"):
            ap.error(f"--json não vale para `{a.cmd}` (esse subcomando não tem saída JSON)")
        a.json = True

    if a.cmd == "install":
        from .commands import install
        return install.run(a)
    if a.cmd == "update":
        from .commands import update
        return update.run(a)
    if a.cmd == "doctor":
        from .commands import doctor
        return doctor.run(a)
    if a.cmd == "setup":
        from .commands import setup
        return setup.run(a)

    if a.cmd == "tools":
        from . import tools
        rows = tools.listing()
        print(json.dumps(rows, indent=2, ensure_ascii=False) if a.json else tools.text_listing(rows))
        return 0

    if a.cmd == "status":
        from . import status
        try:
            rep = status.report(a.contrato)
        except status.StatusError as e:
            print(f"status: {e}", file=sys.stderr)
            return 2
        print(json.dumps(rep, indent=2, ensure_ascii=False) if a.json else status.text(rep))
        return 0

    if a.cmd == "list":
        from . import catalog
        d = paths.data_dir()
        if a.grupo and a.what != "angles":
            ap.error("--grupo só vale com `list angles`")
        rows = {"templates": lambda: catalog.templates(d), "motion": lambda: catalog.motion(d), "voices": catalog.voices,
                "angles": lambda: catalog.angles(d, grupo=a.grupo)}[a.what]()
        if a.json:
            print(json.dumps(rows, indent=2, ensure_ascii=False))
        elif a.what == "angles":
            for r in rows:
                print(f"{r['id']:30s} {r['grupo']:11s} {r['nome']}")
        elif a.what == "templates":
            for r in rows:
                print(f"{r['id']:28s} {r['status']:9s} {r['duracao_s']:>5}s  {'renderizável' if r['renderizavel'] else 'sem composição':15s} {r['setor']}")
        elif a.what == "motion":
            for r in rows:
                print(f"{r['id']:30s} {r['status'] or '':9s} {str(r['duration_s'] or ''):>5}  {r['title'][:70]}")
        else:
            for r in rows:
                print(f"{r['id']:11s} {r['desc']}")
        return 0
    if a.cmd == "init":
        from . import scaffold
        data = scaffold.skeleton(a.cliente, a.campanha, a.template, a.ano, a.nome, a.drive_nome)
        out = a.out or scaffold.default_out(data["campanha"]["id"], a.cliente)
        scaffold.write(out, data, a.force)
        print(f"contrato: {out}\npróximo: preencha os TODO (só fatos de coleta/) e rode `simplicio-video validate {out}`")
        return 0

    if a.cmd == "mcp":
        from . import mcp_server
        mcp_server.main()
        return 0
    if a.cmd == "run":
        if a.json:
            return _run_json(a)
        from . import pipeline
        pipeline.run_all(a.contrato, provider=a.provider, backend=a.backend, accelerator=a.accelerator, quality=a.quality,
                         timeout=a.timeout, force_voice=a.force_voice, log=print)
        return 0
    if a.cmd == "validate" and a.json:
        return _validate_json(a)
    if a.cmd == "render" and a.json:
        return _render_json(a)
    from . import contract as ct
    c = ct.load(a.contrato)
    if a.cmd == "validate":
        rep = ct.validate(c, need_lock=a.need_lock)
        for e in rep.errors:
            print(f"ERRO   {e}")
        for w in rep.warnings:
            print(f"aviso  {w}")
        sc = c.scenes() if not ct.schema_errors(c.data) else []
        if sc:
            print("cenas: " + " | ".join(f"{s['id']} {s['_start']}-{s['_end']}s" for s in sc))
        print("OK: contrato válido" if rep.ok else f"FALHOU: {len(rep.errors)} erro(s)")
        return 0 if rep.ok else 1
    if a.cmd == "voice":
        from . import voice
        rep = ct.validate(c)
        if not rep.ok and any(not e.startswith("voice:") for e in rep.errors):
            print("contrato inválido:\n  " + "\n  ".join(rep.errors), file=sys.stderr)
            return 1
        voice.run(c, provider=a.provider, force=a.force, only=a.only, concurrency=a.concurrency)
        return 0
    if a.cmd == "render":
        from . import despacho, render
        if a.preview:
            if a.backend != "local":
                print("render --preview: só no backend local", file=sys.stderr)
                return 2
            render.render_preview(c, out=a.out, workdir=a.workdir)
            return 0
        despacho.do_render(c, a.backend, out=a.out, quality=a.quality, workdir=a.workdir, gpu=a.gpu, accelerator=a.accelerator,
                           timeout=a.timeout, gpu_encode=a.gpu_encode)
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
