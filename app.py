"""Site do Rancho Luiz Borges em Streamlit.

Para rodar no computador:
    pip install -r requirements.txt
    streamlit run app.py
"""

import inspect
from datetime import date, datetime, timedelta
from html import escape
from pathlib import Path
from urllib.parse import quote

import streamlit as st
from PIL import Image, ImageOps

# ----------------------------------------------------------------------------
# DADOS DO RANCHO: troque aqui e o site inteiro se ajusta.
# Quando os valores estiverem definidos, preencha as diárias e o formulário
# passa a mostrar uma estimativa do total.
# ----------------------------------------------------------------------------
CONFIG = {
    "nome": "Rancho Luiz Borges",
    "cidade": "Pimenta, MG",
    "whatsapp": "+553799568299",  # 55 + DDD + número, só dígitos
    "telefone": "(37) 9956-8299",
    "airbnb": "https://www.airbnb.com.br/rooms/1572749622286317572",
    "diaria_semana": None,  # ex.: 900  (domingo a quinta)
    "diaria_fim_de_semana": None,  # ex.: 1400 (sexta e sábado)
    "limpeza": None,  # ex.: 250
    "hospedes_max": 12,
}

PASTA = Path(__file__).parent / "fotos"

# ----------------------------------------------------------------------------
# COMPATIBILIDADE: o app roda em versões antigas e novas do Streamlit.
# Parâmetros que a versão instalada não conhece são ignorados.
# ----------------------------------------------------------------------------
def _versao_streamlit() -> tuple:
    try:
        return tuple(int(x) for x in st.__version__.split(".")[:2])
    except Exception:
        return (0, 0)


VERSAO = _versao_streamlit()
ICONES = VERSAO >= (1, 36)  # ícones ":material/...", disponíveis a partir do 1.36


def _parametros(func) -> dict:
    try:
        return dict(inspect.signature(func).parameters)
    except (TypeError, ValueError):
        return {}


def chamar(func, *args, **kwargs):
    """Chama uma função do Streamlit passando só os parâmetros que ela aceita."""
    params = _parametros(func)
    if not params or any(p.kind == p.VAR_KEYWORD for p in params.values()):
        return func(*args, **kwargs)
    return func(*args, **{k: v for k, v in kwargs.items() if k in params})


def _largura_total(func) -> dict:
    params = _parametros(func)
    if VERSAO >= (1, 50) and "width" in params:
        return {"width": "stretch"}
    if "use_container_width" in params:
        return {"use_container_width": True}
    return {"use_column_width": True}


def imagem(fonte, alvo=st) -> None:
    chamar(alvo.image, fonte, **_largura_total(alvo.image))


def botao(alvo, rotulo: str, icone: str | None = None, largo: bool = False, **kwargs) -> bool:
    if icone and ICONES:
        kwargs["icon"] = icone
    if largo:
        kwargs.update(_largura_total(alvo.button))
    return chamar(alvo.button, rotulo, **kwargs)


def colunas(spec, **kwargs):
    return chamar(st.columns, spec, **kwargs)


def bloco(chave: str):
    """Container com nome (usado pelo CSS). Em versões sem 'key', vira um container comum."""
    return chamar(st.container, key=chave)


_DIALOGO = getattr(st, "dialog", None) or getattr(st, "experimental_dialog", None)


# (arquivo, legenda) na ordem do visualizador de fotos
FOTOS = [
    ("capa-lago.jpg", "Piscina com o deck, o lago e as serras ao fundo"),
    ("casa-piscina-noite.jpg", "A casa e a piscina vistas do deck, à noite"),
    ("piscina-palmeira.jpg", "Piscina e palmeira iluminadas"),
    ("varanda.jpg", "Varanda com vista para o jardim"),
    ("gramado-gourmet.jpg", "Gramado e salão gourmet envidraçado"),
    ("deck-gourmet.jpg", "Deck de madeira, pergolado e área gourmet"),
    ("deck.jpg", "Deck de madeira de frente para a casa"),
    ("garagem.jpg", "Garagem coberta e coqueiros"),
    ("varanda-2.jpg", "Varanda com bancos de madeira"),
    ("evento-cerimonia.jpg", "Cerimônia de casamento montada no gramado"),
    ("evento-altar.jpg", "Altar de flores na beira do lago"),
    ("evento-salao.jpg", "Salão decorado para a recepção"),
]

ESTRUTURA = [
    ("Quartos", [
        "<b>Quarto 1:</b> 1 cama de casal e 1 de solteiro",
        "<b>Quarto 2:</b> 1 cama de casal",
        "<b>Quarto 3:</b> 1 cama de casal e 1 de solteiro",
        "<b>Quarto 4:</b> 1 cama de casal e 2 de solteiro",
    ]),
    ("Área externa", [
        "Piscina com cascata, de frente para o lago",
        "Deck de madeira com vista para o lago e as serras",
        "Pérgolas com redes e pergolado de madeira",
        "Gramado, palmeiras, pomar e jardim iluminado",
    ]),
    ("Casa e área gourmet", [
        "Casa de dois andares com varanda",
        "3 banheiros, cozinha e Wi-Fi",
        "Salão gourmet envidraçado com mesas de madeira",
        "Área própria para churrasco",
    ]),
    ("Acesso e segurança", [
        "Estacionamento gratuito, com garagem coberta",
        "Caminho iluminado até a entrada",
        "4 câmeras, só nas áreas externas",
        "A 2,5 km do centro de Pimenta",
    ]),
]

REGRAS = [
    ("Horários", "Check-in a partir das 12h e check-out até as 17h. Ficar além do horário sem autorização pode gerar cobrança extra."),
    ("Hóspedes", "Só ficam as pessoas informadas na reserva. Visitas não são permitidas, nem por pouco tempo."),
    ("Som", "Som ambiente moderado. Silêncio a partir das 22h, inclusive na área externa. Som automotivo e caixas de alta potência são proibidos."),
    ("Festas e eventos", "Só com aviso na hora da reserva e aprovação do proprietário."),
    ("Piscina", "Uso por conta e risco dos hóspedes. Crianças sempre com um adulto. Nada de vidro e nada de correr na borda."),
    ("Lago", "A margem não tem cerca. É proibido jogar lixo no lago ou no gramado."),
    ("Terreno", "Tem desníveis, escadas e caminhos de pedra. Carros não podem ficar na grama."),
    ("Churrasco e fumo", "Churrasco só na área indicada, sem churrasqueira portátil ou fogo no gramado. Fumar só do lado de fora."),
    ("Animais", "Só com autorização prévia. Pets fora das camas, sofás e área da piscina."),
    ("Lixo e limpeza", "Deixe a casa organizada. Não há coleta no local: o lixo vai para a caçamba mais próxima, na cidade."),
]

DISTANCIAS = [
    ("Centro de Pimenta", "", "2,5"),
    ("Piumhi", "", "28"),
    ("Santo Hilário", "", "28"),
    ("Capitólio", "Cânions e passeios no Lago de Furnas", "40"),
    ("Serra da Canastra", "", "90"),
]

SEMANA = ["seg", "ter", "qua", "qui", "sex", "sáb", "dom"]  # date.weekday(): segunda = 0

ICONE_WHATS = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M21 11.5a8.5 8.5 0 0 1-12.6 7.4L3 20.5l1.6-5.2A8.5 8.5 0 1 1 21 11.5z"/></svg>'
)
ICONE_OK = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" '
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7"/></svg>'
)
ICONE_ESTRELA = (
    '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.5l2.9 6.1 6.6.8-4.9 4.6 '
    '1.3 6.6L12 17.3l-5.9 3.3 1.3-6.6-4.9-4.6 6.6-.8z"/></svg>'
)

CSS = """
<style>
@import url("https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wdth,wght@12..96,75..100,500..800&family=Figtree:wght@400;500;600;700&display=swap");
:root{
  --paper:#F2F5F0; --paper-2:#E6ECE6; --surface:#FFFFFF;
  --ink:#14251F; --muted:#55675E; --line:#D3DCD5; --line-strong:#B5C3BA;
  --band:#1D4A42; --band-ink:#EEF3EE; --band-line:#2F5E55;
  --agua:#2F7178; --sol:#E3AE12; --sol-ink:#261E05;
  --f-display:"Bricolage Grotesque","Trebuchet MS",sans-serif;
}
[data-testid="stHeader"]{display:none}
.block-container,[data-testid="stMainBlockContainer"]{max-width:1152px;padding-top:1.25rem;padding-bottom:3rem;
  padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px))}
[data-testid="stHeaderActionElements"]{display:none}
.stMarkdown p{margin:0}

/* barra do topo */
.topo{display:flex;align-items:center;gap:24px;padding:4px 2px 6px}
.marca{display:flex;align-items:center;gap:10px;margin-right:auto;font-family:var(--f-display);font-weight:700;font-size:1.15rem;color:var(--ink) !important;text-decoration:none !important;letter-spacing:-.01em}
.nav{display:flex;gap:20px}
.nav a{color:var(--ink) !important;text-decoration:none !important;font-size:.95rem;opacity:.75}
.nav a:hover{opacity:1}
@media (max-width:900px){.nav{display:none}}

/* botões em HTML */
.btn{display:inline-flex;align-items:center;justify-content:center;gap:9px;min-height:46px;padding:0 22px;border-radius:999px;border:2px solid transparent;font-weight:600;font-size:.98rem;line-height:1.1;text-decoration:none !important;transition:transform .15s ease}
.btn:hover{transform:translateY(-1px)}
.btn svg{width:18px;height:18px;flex:none}
.btn-sol{background:var(--sol);color:var(--sol-ink) !important}
.btn-verde{background:var(--band);color:var(--band-ink) !important}
.btn-borda{background:transparent;color:inherit !important;border-color:currentColor}
.btn-linha{background:transparent;color:var(--ink) !important;border-color:var(--line-strong)}
.btn-sm{min-height:38px;padding:0 16px;font-size:.9rem}
.btn-bloco{display:flex;width:100%}
.btn-off{opacity:.45;pointer-events:none}
.acoes{display:flex;flex-wrap:wrap;gap:12px}

/* capa */
.st-key-hero{background:var(--band);color:var(--band-ink);border-radius:24px;padding:clamp(24px,5vw,56px) clamp(18px,4vw,48px) clamp(18px,3vw,32px);gap:22px}
.st-key-hero *{color:inherit}
.eyebrow{font-size:.76rem;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:var(--agua) !important;margin:0 0 10px !important}
.st-key-hero .eyebrow{color:var(--sol) !important}
.titulo-capa{margin:0 0 18px;font-family:var(--f-display);font-weight:800;font-stretch:84%;font-size:clamp(2.5rem,7.6vw,5.6rem);line-height:.92;letter-spacing:-.03em;max-width:12ch;text-wrap:balance;padding:0}
.titulo-capa em{font-style:normal;color:var(--sol) !important}
.lead{max-width:52ch;font-size:clamp(1.05rem,1.7vw,1.2rem);opacity:.9;margin:0 0 22px !important}
.specs{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));margin:6px 0 0;border-top:1px solid var(--band-line)}
.specs div{padding:16px 10px 2px 0;min-width:0}
.specs dd{margin:0;font-family:var(--f-display);font-weight:700;font-size:clamp(1.3rem,2.6vw,1.9rem);line-height:1.05;font-variant-numeric:tabular-nums;white-space:nowrap}
.specs dt{margin-top:4px;font-size:.74rem;letter-spacing:.1em;text-transform:uppercase;opacity:.72}
@media (max-width:720px){.specs{grid-template-columns:repeat(3,minmax(0,1fr))}}
.st-key-hero [data-testid="stImage"] img{border-radius:16px}

/* seções */
.secao{display:grid;gap:12px;max-width:62ch;margin:clamp(48px,7vw,88px) 0 clamp(20px,3vw,32px);scroll-margin-top:16px}
.secao h2{margin:0;padding:0;font-family:var(--f-display);font-weight:700;font-size:clamp(1.9rem,4.4vw,3rem);line-height:1.02;letter-spacing:-.022em;text-wrap:balance;color:var(--ink)}
.secao .sub{color:var(--muted);font-size:1.07rem}
.texto-2col{display:grid;gap:18px 40px;margin-bottom:8px}
@media (min-width:900px){.texto-2col{grid-template-columns:1fr 1fr}}
.texto-2col p{max-width:60ch;font-size:1.02rem;line-height:1.65}
[data-testid="stImage"] img{border-radius:14px}
.legenda{font-size:.86rem;color:var(--muted);margin-top:-6px !important}

/* estrutura */
.st-key-painel-estrutura,.st-key-painel-regras{background:var(--paper-2);border-radius:24px;padding:clamp(4px,2vw,16px) clamp(18px,4vw,44px) clamp(28px,4vw,44px)}
.st-key-painel-estrutura .secao,.st-key-painel-regras .secao{margin-top:clamp(28px,4vw,44px)}
.amen{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,230px),1fr));gap:32px 28px}
.amen-g{border-top:2px solid var(--ink);padding-top:14px;min-width:0}
.amen-g h3{margin:0 0 12px;padding:0;font-family:var(--f-display);font-weight:700;font-size:1.25rem;color:var(--ink)}
.amen-g ul{list-style:none;margin:0;padding:0;display:grid;gap:9px}
.amen-g li{display:grid;grid-template-columns:8px 1fr;gap:12px;margin:0;padding:0}
.amen-g li::before{content:"";width:8px;height:8px;margin-top:.62em;border-radius:50%;background:var(--sol)}

/* eventos */
.ticks{list-style:none;margin:0 0 22px;padding:0;display:grid;gap:10px}
.ticks li{display:grid;grid-template-columns:22px 1fr;gap:10px;margin:0;padding:0}
.ticks svg{width:20px;height:20px;margin-top:.15em;color:var(--agua)}
.fino{font-size:.86rem;color:var(--muted);margin-top:14px !important}
[data-testid="stVideo"] video,.stVideo video{border-radius:14px}

/* reserva */
.forma{display:grid;gap:6px;padding:18px 0;border-bottom:1px solid var(--line)}
.forma:first-child{border-top:1px solid var(--line)}
.forma h3{margin:0;padding:0;font-family:var(--f-display);font-weight:700;font-size:1.3rem;color:var(--ink)}
.forma p{color:var(--muted);max-width:50ch}
.forma .btn{justify-self:start;margin-top:8px}
.nota{display:inline-flex;align-items:center;gap:6px;font-weight:600}
.nota svg{width:16px;height:16px;fill:var(--sol)}
.horarios{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin:22px 0 0}
.horarios div{padding:14px 16px;border-radius:14px;background:var(--surface);border:1px solid var(--line)}
.horarios dt{font-size:.76rem;letter-spacing:.1em;text-transform:uppercase;color:var(--muted);font-weight:600}
.horarios dd{margin:2px 0 0;font-family:var(--f-display);font-weight:700;font-size:1.35rem}
.st-key-simulador{background:var(--surface);border-radius:22px;padding:clamp(18px,3vw,30px);box-shadow:0 24px 48px -32px rgba(20,37,31,.55)}
.st-key-simulador h3{margin:0;padding:0;font-family:var(--f-display);font-weight:700;font-size:1.5rem;color:var(--ink)}
.conta{display:grid;gap:9px;margin:4px 0 0;padding-top:14px;border-top:1px dashed var(--line-strong)}
.conta div{display:flex;justify-content:space-between;align-items:baseline;gap:16px}
.conta dt{color:var(--muted);font-size:.94rem}
.conta dd{margin:0;font-weight:600;text-align:right;font-variant-numeric:tabular-nums}
.total{display:flex;justify-content:space-between;align-items:baseline;gap:16px;margin-top:12px;padding-top:12px;border-top:2px solid var(--ink)}
.total span{font-weight:600}
.total strong{font-family:var(--f-display);font-weight:800;font-size:clamp(1.4rem,4vw,2rem);letter-spacing:-.02em;text-align:right}
.total strong.txt{font-size:1.15rem;font-weight:700;letter-spacing:0}

/* regras */
.regras{display:grid;gap:0 48px;margin:0}
@media (min-width:720px){.regras{grid-template-columns:repeat(2,minmax(0,1fr))}}
.regras div{display:grid;grid-template-columns:minmax(0,9.5rem) minmax(0,1fr);gap:16px;padding:15px 0;border-bottom:1px solid var(--line-strong)}
.regras dt{font-weight:700}
.regras dd{margin:0;color:var(--muted)}
@media (max-width:420px){.regras div{grid-template-columns:1fr;gap:2px}}
.regras-nota{margin-top:22px !important;color:var(--muted);font-size:.94rem;max-width:62ch}

/* como chegar */
.dist{margin:0;display:grid}
.dist div{display:flex;justify-content:space-between;align-items:baseline;gap:16px;padding:14px 0;border-bottom:1px solid var(--line)}
.dist dt span{display:block;font-size:.88rem;color:var(--muted)}
.dist dd{margin:0;font-family:var(--f-display);font-weight:700;font-size:1.4rem;white-space:nowrap}
.dist dd small{font-family:inherit;font-weight:600;font-size:.85rem;color:var(--muted);margin-left:3px}
.chegar-txt{display:grid;gap:16px;justify-items:start}
.chegar-txt p{max-width:52ch}

/* contato */
.st-key-contato{background:var(--band);color:var(--band-ink);border-radius:24px;padding:clamp(32px,6vw,72px) clamp(18px,4vw,48px);margin-top:clamp(48px,7vw,88px)}
.st-key-contato *{color:inherit}
.st-key-contato h2{margin:0 0 14px;padding:0;font-family:var(--f-display);font-weight:700;font-size:clamp(1.9rem,4.4vw,3rem);line-height:1.02;letter-spacing:-.022em;max-width:18ch}
.st-key-contato p{opacity:.85;margin-bottom:18px !important}
.fone{font-family:var(--f-display);font-weight:800;font-size:clamp(1.8rem,5vw,2.7rem);letter-spacing:-.02em;user-select:all;display:block;margin-bottom:20px}
.rodape{display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px 24px;padding:22px 4px 0;font-size:.86rem;color:var(--muted)}

/* visualizador de fotos */
.st-key-visualizador [data-testid="stImage"] img{max-height:68vh;width:100%;object-fit:contain;background:#0b1512}
.lb-leg{text-align:center;font-size:.95rem}
.lb-leg span{display:block;color:var(--muted);font-size:.85rem;font-variant-numeric:tabular-nums}

@media (prefers-reduced-motion:reduce){.btn{transition:none}.btn:hover{transform:none}}
</style>
"""


# ----------------------------------------------------------------------------
# Funções auxiliares
# ----------------------------------------------------------------------------
def html(conteudo: str) -> None:
    chamar(st.markdown, conteudo, unsafe_allow_html=True, anchors=False)


def secao(ancora: str, eyebrow: str, titulo: str, sub: str = "") -> None:
    sub_html = f'<p class="sub">{sub}</p>' if sub else ""
    html(f'<div class="secao" id="{ancora}"><p class="eyebrow">{eyebrow}</p><h2>{titulo}</h2>{sub_html}</div>')


@st.cache_data(show_spinner=False)
def recorte(arquivo: str, proporcao: float = 4 / 3, largura: int = 1000) -> Image.Image:
    """Abre a foto e recorta no centro para a proporção pedida (largura / altura)."""
    im = ImageOps.exif_transpose(Image.open(PASTA / arquivo)).convert("RGB")
    w, h = im.size
    if w / h > proporcao:
        nw = int(h * proporcao)
        x = (w - nw) // 2
        im = im.crop((x, 0, x + nw, h))
    else:
        nh = int(w / proporcao)
        y = (h - nh) // 2
        im = im.crop((0, y, w, y + nh))
    im.thumbnail((largura, largura))
    return im


def hoje_brasil() -> date:
    try:
        from zoneinfo import ZoneInfo

        return datetime.now(ZoneInfo("America/Sao_Paulo")).date()
    except Exception:
        return date.today()


def reais(valor: float) -> str:
    return "R$ " + f"{valor:,.0f}".replace(",", ".")


def plural(n: int, um: str, varios: str) -> str:
    return f"{n} {um if n == 1 else varios}"


def link_whats(mensagem: str = "") -> str:
    base = f"https://wa.me/{CONFIG['whatsapp']}"
    return f"{base}?text={quote(mensagem)}" if mensagem else base


def mudar_foto(passo: int) -> None:
    st.session_state.foto = (st.session_state.get("foto", 0) + passo) % len(FOTOS)


def _visualizador() -> None:
    i = st.session_state.get("foto", 0) % len(FOTOS)
    arquivo, legenda = FOTOS[i]
    with bloco("visualizador"):
        imagem(str(PASTA / arquivo))
    c1, c2, c3 = colunas([1, 2, 1], vertical_alignment="center")
    botao(c1, "Anterior", icone=":material/chevron_left:", largo=True, on_click=mudar_foto, args=(-1,), key="lb_ant")
    with c2:
        html(f'<p class="lb-leg">{legenda}<span>{i + 1} / {len(FOTOS)}</span></p>')
    botao(c3, "Próxima", icone=":material/chevron_right:", largo=True, icon_position="right", on_click=mudar_foto, args=(1,), key="lb_prox")


visualizador = _DIALOGO("Fotos do rancho", width="large")(_visualizador) if _DIALOGO else None


def ajustar_saida() -> None:
    """Se a entrada passar da saída, empurra a saída para 2 diárias depois."""
    if st.session_state.saida <= st.session_state.entrada:
        st.session_state.saida = st.session_state.entrada + timedelta(days=2)


# ----------------------------------------------------------------------------
# Página
# ----------------------------------------------------------------------------
try:
    st.set_page_config(page_title=CONFIG["nome"], page_icon=":material/cottage:" if ICONES else None, layout="wide")
except Exception:
    st.set_page_config(page_title=CONFIG["nome"], layout="wide")
html(CSS)

# Barra do topo
html(
    f"""<div class="topo">
  <a class="marca" href="#topo"><svg width="30" height="30" viewBox="0 0 30 30" aria-hidden="true">
    <circle cx="15" cy="12" r="7" fill="#E3AE12"/><path d="M1 26 Q8 17 15 21 T29 22 V29 H1Z" fill="#1D4A42"/></svg>{CONFIG['nome']}</a>
  <nav class="nav" aria-label="Seções">
    <a href="#rancho">O rancho</a><a href="#estrutura">Estrutura</a><a href="#eventos">Eventos</a>
    <a href="#reserva">Reserva</a><a href="#regras">Regras</a><a href="#chegar">Como chegar</a>
  </nav>
  <a class="btn btn-verde btn-sm" href="#reserva">Reservar</a>
</div>"""
)

# Capa
with bloco("hero"):
    html(
        f"""<div id="topo">
<p class="eyebrow">Casa de temporada · {CONFIG['cidade']}</p>
<h1 class="titulo-capa">Fim de semana com vista para o <em>lago</em>.</h1>
<p class="lead">Casa de dois andares na beira do lago, com piscina, deck de madeira, área gourmet envidraçada e gramado até a água. Recebe até {CONFIG['hospedes_max']} pessoas em 4 quartos, a 2,5 km do centro de Pimenta.</p>
<div class="acoes">
  <a class="btn btn-sol" href="#reserva">Consultar datas</a>
  <a class="btn btn-borda" href="{CONFIG['airbnb']}" target="_blank" rel="noopener">Ver no Airbnb</a>
</div>
<dl class="specs">
  <div><dd>{CONFIG['hospedes_max']}</dd><dt>hóspedes</dt></div>
  <div><dd>4</dd><dt>quartos</dt></div>
  <div><dd>8</dd><dt>camas</dt></div>
  <div><dd>3</dd><dt>banheiros</dt></div>
  <div><dd>2,5 km</dd><dt>até o centro</dt></div>
  <div><dd>28 km</dd><dt>até Piumhi</dt></div>
</dl></div>"""
    )
    imagem(recorte("capa-lago.jpg", 16 / 8, 1800))

# O rancho + galeria
secao("rancho", "O rancho", "Casa inteira para o seu grupo, de frente para o lago.")
html(
    """<div class="texto-2col">
<p>O Rancho Luiz Borges é uma propriedade rural em Pimenta, no Centro-Oeste de Minas. A casa de dois andares fica no alto do terreno, cercada de palmeiras, e o gramado desce em níveis até a piscina, o deck de madeira e a beira do lago.</p>
<p>É um lugar pensado para famílias e grupos que querem descansar com espaço de sobra. À noite, o jardim iluminado deixa tudo aproveitável. Fica a 2,5 km do centro e serve de base para conhecer Capitólio e a Serra da Canastra.</p>
</div>"""
)
g_grande, g_a, g_b = colunas([2, 1, 1], gap="small")
with g_grande:
    imagem(recorte("casa-piscina-noite.jpg", 1.3, 1400))
with g_a:
    imagem(recorte("piscina-palmeira.jpg"))
    imagem(recorte("varanda.jpg"))
with g_b:
    imagem(recorte("gramado-gourmet.jpg"))
    imagem(recorte("deck-gourmet.jpg"))
if visualizador is not None:
    if botao(st, f"Ver todas as {len(FOTOS)} fotos", icone=":material/photo_library:", key="abrir_fotos"):
        st.session_state.foto = 0
        visualizador()
else:
    with st.expander(f"Ver todas as {len(FOTOS)} fotos"):
        for k in range(0, len(FOTOS), 3):
            for col, (arq, leg) in zip(colunas(3), FOTOS[k:k + 3]):
                with col:
                    imagem(recorte(arq))
                    html(f'<p class="legenda">{leg}</p>')

# Estrutura
with bloco("painel-estrutura"):
    secao("estrutura", "Estrutura", "O que tem no rancho.", "8 camas em 4 quartos, 3 banheiros e muita área externa.")
    grupos = "".join(
        f'<div class="amen-g"><h3>{titulo}</h3><ul>{"".join(f"<li><span>{i}</span></li>" for i in itens)}</ul></div>'
        for titulo, itens in ESTRUTURA
    )
    html(f'<div class="amen">{grupos}</div>')

# Eventos
ev_texto, ev_midia = colunas([1, 1.1], gap="large", vertical_alignment="center")
with ev_texto:
    secao(
        "eventos",
        "Casamentos e eventos",
        "Um gramado na beira do lago para o seu evento.",
        "O rancho já recebeu cerimônias de casamento no gramado de frente para a água, com a recepção montada no salão e em volta da piscina.",
    )
    itens = [
        "Gramado amplo na beira do lago para a cerimônia",
        "Salão gourmet envidraçado para a recepção",
        "Deck e área da piscina para mesas ao ar livre",
        "Vista para o lago e as serras ao fundo",
    ]
    msg_evento = (
        f"Olá! Vi o site do {CONFIG['nome']} e gostaria de consultar uma data para evento.\n"
        "Tipo de evento: \nData: \nNúmero de convidados: "
    )
    html(
        '<ul class="ticks">' + "".join(f"<li>{ICONE_OK}<span>{t}</span></li>" for t in itens) + "</ul>"
        f'<a class="btn btn-verde" href="{link_whats(msg_evento)}" target="_blank" rel="noopener">{ICONE_WHATS}Consultar data para evento</a>'
        '<p class="fino">Eventos são combinados com o proprietário antes da reserva: data, número de convidados e estrutura.</p>'
    )
with ev_midia:
    m_video, m_fotos = colunas(2, gap="small")
    with m_video:
        chamar(st.video, str(PASTA / "evento-video.mp4"), autoplay=True, muted=True, loop=True)
        html('<p class="legenda">Recepção montada na piscina</p>')
    with m_fotos:
        imagem(recorte("evento-cerimonia.jpg", 9 / 8))
        imagem(recorte("evento-salao.jpg", 9 / 8))

# Reserva
secao("reserva", "Reserva", "Escolha as datas e peça sua reserva.", "O aluguel é da casa inteira. Você pode reservar direto pelo WhatsApp ou pelo Airbnb.")
r_info, r_form = colunas([1, 1.08], gap="large")
with r_info:
    html(
        f"""<div class="forma"><h3>Direto pelo WhatsApp</h3>
<p>Preencha as datas e mande a mensagem pronta. A resposta vem com a disponibilidade e o valor para o seu período.</p></div>
<div class="forma"><h3>Pelo Airbnb</h3>
<p>Reserve e pague pela plataforma, com as garantias do Airbnb.</p>
<span class="nota">{ICONE_ESTRELA}5,0 no Airbnb · 1 avaliação</span>
<a class="btn btn-linha btn-sm" href="{CONFIG['airbnb']}" target="_blank" rel="noopener">Abrir anúncio no Airbnb</a></div>
<dl class="horarios"><div><dt>Check-in</dt><dd>a partir das 12h</dd></div><div><dt>Check-out</dt><dd>até as 17h</dd></div></dl>"""
    )

with r_form:
    with bloco("simulador"):
        html("<h3>Consultar disponibilidade</h3>")
        hoje = hoje_brasil()
        sexta = hoje + timedelta(days=(4 - hoje.weekday()) % 7 or 7)
        if "entrada" not in st.session_state:
            st.session_state.entrada = sexta
            st.session_state.saida = sexta + timedelta(days=2)
        c1, c2 = colunas(2)
        entrada = c1.date_input("Entrada", min_value=hoje, format="DD/MM/YYYY", key="entrada", on_change=ajustar_saida)
        saida = c2.date_input("Saída", min_value=hoje + timedelta(days=1), format="DD/MM/YYYY", key="saida")
        c3, c4 = colunas(2)
        hospedes = c3.number_input("Hóspedes", min_value=1, max_value=CONFIG["hospedes_max"], value=8, step=1, key="hospedes")
        nome = c4.text_input("Seu nome", placeholder="Como te chamamos?", key="nome")

        erro = ""
        if not entrada or not saida:
            erro = "Escolha as datas de entrada e saída."
        elif entrada < hoje:
            erro = "A data de entrada já passou. Escolha uma data a partir de hoje."
        elif saida <= entrada:
            erro = "A saída precisa ser depois da entrada."
        elif (saida - entrada).days > 30:
            erro = "Para mais de 30 diárias, fale direto pelo WhatsApp."

        if erro:
            chamar(st.warning, erro, icon=":material/event_busy:" if ICONES else None)
            html(f'<span class="btn btn-verde btn-bloco btn-off" aria-disabled="true">{ICONE_WHATS}Enviar pelo WhatsApp</span>')
        else:
            noites = (saida - entrada).days
            dias = [entrada + timedelta(days=k) for k in range(noites)]
            fds = sum(1 for d in dias if d.weekday() in (4, 5))  # sexta e sábado
            sem = noites - fds

            def fmt(d: date) -> str:
                return f"{SEMANA[d.weekday()]} {d:%d/%m}"

            linhas = [("Período", f"{fmt(entrada)} a {fmt(saida)}")]
            total = None
            if CONFIG["diaria_semana"] is not None and CONFIG["diaria_fim_de_semana"] is not None:
                if sem:
                    linhas.append((f"{plural(sem, 'diária', 'diárias')} de semana × {reais(CONFIG['diaria_semana'])}", reais(sem * CONFIG["diaria_semana"])))
                if fds:
                    linhas.append((f"{plural(fds, 'diária', 'diárias')} de sexta ou sábado × {reais(CONFIG['diaria_fim_de_semana'])}", reais(fds * CONFIG["diaria_fim_de_semana"])))
                if CONFIG["limpeza"]:
                    linhas.append(("Taxa de limpeza", reais(CONFIG["limpeza"])))
                total = sem * CONFIG["diaria_semana"] + fds * CONFIG["diaria_fim_de_semana"] + (CONFIG["limpeza"] or 0)
                rotulo, valor, classe = "Total estimado", reais(total), ""
            else:
                linhas += [("Diárias", str(noites)), ("Hóspedes", str(hospedes))]
                rotulo, valor, classe = "Valor", "Informado na resposta", "txt"

            html(
                '<dl class="conta">' + "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in linhas) + "</dl>"
                f'<div class="total"><span>{rotulo}</span><strong class="{classe}">{valor}</strong></div>'
            )

            nome_limpo = (nome or "").strip()
            mensagem = (
                f"Olá! Vi o site do {CONFIG['nome']} e gostaria de consultar a disponibilidade.\n"
                + (f"Nome: {nome_limpo}\n" if nome_limpo else "")
                + f"Entrada: {entrada:%d/%m/%Y} ({SEMANA[entrada.weekday()]})\n"
                + f"Saída: {saida:%d/%m/%Y} ({SEMANA[saida.weekday()]})\n"
                + f"Diárias: {noites}\n"
                + f"Hóspedes: {hospedes}\n"
                + (f"Estimativa do site: {reais(total)}\nA data está disponível?" if total is not None else "Qual o valor para essas datas?")
            )
            html(f'<a class="btn btn-verde btn-bloco" href="{escape(link_whats(mensagem))}" target="_blank" rel="noopener">{ICONE_WHATS}Enviar pelo WhatsApp</a>')
            with st.expander("Ver a mensagem que será enviada"):
                chamar(st.code, mensagem, language=None, wrap_lines=True)
        html('<p class="fino">A data só fica garantida depois da confirmação do proprietário.</p>')

# Regras
with bloco("painel-regras"):
    secao("regras", "Regras da casa", "O combinado para todo mundo aproveitar.")
    html(
        '<dl class="regras">' + "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in REGRAS) + "</dl>"
        '<p class="regras-nota">O descumprimento das regras pode levar a advertência, multa ou cancelamento imediato da estadia, sem reembolso.</p>'
    )

# Como chegar
secao("chegar", "Como chegar", "Pimenta, MG, no caminho de Capitólio e da Canastra.")
d_lista, d_texto = colunas([1.1, 1], gap="large")
with d_lista:
    html(
        '<dl class="dist">'
        + "".join(
            f'<div><dt>{lugar}{f"<span>{obs}</span>" if obs else ""}</dt><dd>{km}<small>km</small></dd></div>'
            for lugar, obs, km in DISTANCIAS
        )
        + "</dl>"
    )
with d_texto:
    html(
        """<div class="chegar-txt">
<p>O rancho é uma propriedade rural a 2,5 km do centro de Pimenta, perto de mercado, padaria e posto.</p>
<p style="color:var(--muted)">Peça a localização exata pelo WhatsApp ou veja a região no mapa.</p>
<a class="btn btn-linha" href="https://www.google.com/maps/search/?api=1&amp;query=Pimenta%2C%20MG" target="_blank" rel="noopener">Ver a região no Google Maps</a>
</div>"""
    )

# Contato
with bloco("contato"):
    html(
        f"""<h2>Tem uma data em mente? Chama no WhatsApp.</h2>
<p>Mande as datas e o número de pessoas. A resposta vem com valor e disponibilidade.</p>
<span class="fone">{CONFIG['telefone']}</span>
<div class="acoes">
  <a class="btn btn-sol" href="{link_whats()}" target="_blank" rel="noopener">{ICONE_WHATS}Abrir conversa</a>
  <a class="btn btn-borda" href="{CONFIG['airbnb']}" target="_blank" rel="noopener">Reservar pelo Airbnb</a>
</div>"""
    )

html(
    f'<div class="rodape"><span>{CONFIG["nome"]} · {CONFIG["cidade"]}</span>'
    f'<span>Aluguel por temporada para até {CONFIG["hospedes_max"]} pessoas</span></div>'
)
