"""Tema visual Secure Data Exchange.

Arah desain (hasil analisis tiga referensi):
- Earnexa      -> latar gelap kehijauan, aksen hijau neon, tombol pill
                  (solid + outline), judul dua bobot dengan kata yang disorot,
                  angka statistik besar.
- Secureon     -> kesan "keamanan": garis sirkuit, label kecil di atas judul,
                  grid sel berbingkai tipis, aksen lime sangat terbatas.
- DeFi Pulse   -> diagram hub-and-spoke, langkah bernomor, node bercentang,
                  warna ungu untuk keadaan "dalam perjalanan".

Aturan warna:
  hijau  = valid / aman / aksi utama
  lime   = penekanan kecil (satuan angka)
  ungu   = data terenkripsi / sedang dikirim
  merah  = ditolak / gagal
  kuning = peringatan
"""

import streamlit as st

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

:root{
  --bg:#070b09; --bg-2:#0a100d; --surface:#0f1713; --surface-2:#141f19;
  --line:rgba(255,255,255,.08); --line-strong:rgba(255,255,255,.18);
  --text:#eef3ef; --soft:#cbd6cf; --muted:#93a399; --faint:#62736a;
  --green:#2fe08a; --green-soft:rgba(47,224,138,.10); --green-line:rgba(47,224,138,.32);
  --lime:#d9f56b;
  --violet:#a193ff; --violet-soft:rgba(161,147,255,.10); --violet-line:rgba(161,147,255,.34);
  --red:#ff6b6b; --red-soft:rgba(255,107,107,.10); --red-line:rgba(255,107,107,.36);
  --amber:#f6c25b; --amber-soft:rgba(246,194,91,.10); --amber-line:rgba(246,194,91,.34);
  --font:'Outfit',system-ui,-apple-system,'Segoe UI',Roboto,sans-serif;
  --mono:'JetBrains Mono',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;
}

/* ---------- Dasar ---------- */
.stApp, .stApp button, .stApp input, .stApp textarea, .stApp label,
.stApp p, .stApp li, .stApp h1, .stApp h2, .stApp h3, .stApp h4,
[data-testid="stSidebar"]{ font-family:var(--font); }
.stApp{
  background:var(--bg);
  background-image:radial-gradient(900px 460px at 88% -8%, rgba(47,224,138,.07), transparent 62%);
  color:var(--text);
}
[data-testid="stHeader"]{ background:transparent; }
#MainMenu, footer{ visibility:hidden; }
.block-container{ max-width:1180px; padding:2.4rem 2.5rem 4.5rem; }
.stApp p{ line-height:1.6; }
.stApp [data-testid="stVerticalBlock"]{ gap:1rem; }
/* Streamlit memberi margin-bottom:-1rem pada markdown; itu membuat blok HTML kustom menimpa gap. */
.stApp [data-testid="stMarkdownContainer"]:has(> div, > ul, > ol, > dl){ margin-bottom:0 !important; }
[class*="st-key-card"]{ gap:.75rem !important; }

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"]{ background:#060a08; border-right:1px solid var(--line); }
[data-testid="stSidebarUserContent"]{ padding-top:1.2rem; }
.brand{ display:flex; align-items:center; gap:.75rem; padding:.2rem .3rem 1.3rem; }
.brand svg{ flex:none; }
.brand-name{ font-weight:600; font-size:1.05rem; letter-spacing:-.01em; line-height:1.15; color:var(--text); }
.brand-name em{ font-style:normal; color:var(--green); }
.brand-sub{ font:400 .68rem var(--mono); color:var(--faint); letter-spacing:.06em; margin-top:.2rem; }
.side-label{ font:500 .68rem var(--mono); letter-spacing:.14em; text-transform:uppercase; color:var(--faint); padding:.4rem .4rem .5rem; }
.side-block{ margin-top:1.4rem; padding-top:1.2rem; border-top:1px solid var(--line); }
.chips{ display:flex; flex-wrap:wrap; gap:.4rem; padding:0 .2rem; }
.chip{ font:500 .72rem var(--mono); color:var(--soft); border:1px solid var(--line-strong); border-radius:999px; padding:.25rem .65rem; }
.side-status{ display:flex; gap:.7rem; align-items:center; border:1px solid var(--line); border-radius:14px; padding:.75rem .9rem; background:var(--surface); }
.side-status b{ display:block; font-weight:600; font-size:.88rem; }
.side-status small{ color:var(--muted); font-size:.76rem; }
.dot{ flex:none; width:9px; height:9px; border-radius:50%; background:var(--faint); }
.dot.ok{ background:var(--green); box-shadow:0 0 0 4px rgba(47,224,138,.16), 0 0 12px rgba(47,224,138,.55); }
.dot.bad{ background:var(--red); box-shadow:0 0 0 4px rgba(255,107,107,.16); }

[data-testid="stSidebar"] .st-key-nav [data-testid^="stBaseButton"]{
  width:100%; justify-content:flex-start; gap:.65rem; min-height:44px; padding:.5rem .9rem;
  border-radius:12px; background:transparent; border:1px solid transparent;
  color:var(--muted); font-weight:500; box-shadow:none;
}
[data-testid="stSidebar"] .st-key-nav [data-testid^="stBaseButton"] p{ font-size:.95rem; }
[data-testid="stSidebar"] .st-key-nav [data-testid^="stBaseButton"]:hover{
  background:var(--surface-2); color:var(--text); border-color:var(--line);
}
[data-testid="stSidebar"] .st-key-nav [data-testid="stBaseButton-primary"]{
  background:var(--green-soft); color:var(--green); border-color:var(--green-line);
}
[data-testid="stSidebar"] .st-key-nav [data-testid="stBaseButton-primary"]:hover{
  background:rgba(47,224,138,.16); color:var(--green); border-color:var(--green-line);
}
.st-key-nav{ gap:.3rem !important; }
.st-key-nav [data-testid^="stBaseButton"] *{ color:inherit; }
.st-key-nav [data-testid^="stBaseButton"] > div,
.st-key-nav [data-testid^="stBaseButton"] > div > span{ justify-content:flex-start !important; width:100%; }

/* ---------- Tombol utama ---------- */
.stApp [data-testid^="stBaseButton"]{
  min-height:48px; padding:.5rem 1.4rem; border-radius:999px; font-weight:600;
  transition:background .15s, border-color .15s, box-shadow .15s, color .15s;
}
.stApp [data-testid^="stBaseButton"] p{ margin:0; color:inherit; }
.stApp [data-testid="stBaseButton-primary"],
.stApp [data-testid="stBaseButton-primaryFormSubmit"]{
  background:var(--green); color:#04140b; border:1px solid var(--green);
}
.stApp [data-testid="stBaseButton-primary"]:hover,
.stApp [data-testid="stBaseButton-primaryFormSubmit"]:hover{
  background:#5af0a7; border-color:#5af0a7; color:#04140b; box-shadow:0 0 0 4px rgba(47,224,138,.16);
}
.stApp [data-testid="stBaseButton-secondary"],
.stApp [data-testid="stBaseButton-secondaryFormSubmit"]{
  background:transparent; color:var(--text); border:1px solid var(--line-strong);
}
.stApp [data-testid="stBaseButton-secondary"]:hover,
.stApp [data-testid="stBaseButton-secondaryFormSubmit"]:hover{
  border-color:var(--green); color:var(--green); background:var(--green-soft);
}
.stApp [data-testid^="stBaseButton"]:focus-visible{ outline:2px solid var(--green); outline-offset:3px; }

/* ---------- Form & input ---------- */
[data-testid="stForm"]{
  background:var(--surface); border:1px solid var(--line); border-radius:22px; padding:1.7rem 1.7rem 1.5rem;
}
.form-title{ font-weight:600; font-size:1.1rem; margin-bottom:.1rem; }
.form-sub{ color:var(--muted); font-size:.88rem; margin-bottom:.4rem; }
[data-testid="stWidgetLabel"] p{ color:var(--muted); font-size:.82rem; font-weight:500; letter-spacing:.02em; }
div[data-baseweb="input"], div[data-baseweb="select"] > div{
  background:var(--surface-2) !important; border:1px solid var(--line-strong) !important; border-radius:12px !important;
}
div[data-baseweb="base-input"]{ background:transparent !important; border-radius:12px !important; }
div[data-baseweb="input"]:focus-within, div[data-baseweb="select"]:focus-within > div{
  border-color:var(--green) !important; box-shadow:0 0 0 3px rgba(47,224,138,.16) !important;
}
.stApp input{ color:var(--text) !important; }
.stApp input::placeholder{ color:var(--faint) !important; }
[data-testid="stRadio"] [role="radiogroup"]{ gap:.5rem; }
[data-testid="stRadio"] [role="radiogroup"] > label{
  background:var(--surface-2); border:1px solid var(--line-strong); border-radius:999px;
  padding:.4rem 1rem .4rem .8rem; margin:0; transition:border-color .15s, background .15s;
}
[data-testid="stRadio"] [role="radiogroup"] > label:hover{ border-color:var(--green-line); }
[data-testid="stRadio"] [role="radiogroup"] > label:has(input:checked){
  border-color:var(--green); background:var(--green-soft);
}

/* ---------- Kartu / kontainer ---------- */
[class*="st-key-card"]{
  background:var(--surface); border:1px solid var(--line); border-radius:22px; padding:1.5rem 1.6rem;
}
.st-key-hero{
  position:relative; overflow:hidden; border:1px solid var(--green-line); border-radius:30px;
  padding:2.4rem 2.6rem; background:
    radial-gradient(640px 360px at 80% 45%, rgba(47,224,138,.15), transparent 66%),
    linear-gradient(160deg,#0d2018 0%, #08110d 72%);
}
.card-title{ display:flex; align-items:center; justify-content:space-between; gap:1rem; margin-bottom:.15rem; }
.card-title h3{ margin:0; padding:0; font-size:1.08rem; font-weight:600; letter-spacing:-.01em; }
.stApp .card-note{ color:var(--muted); font-size:.85rem; line-height:1.55; margin:.2rem 0 0 !important; }

/* ---------- Judul halaman ---------- */
.eyebrow{
  display:inline-flex; align-items:center; gap:.5rem; padding:.38rem .9rem .38rem .75rem;
  border:1px solid var(--line-strong); border-radius:999px; color:var(--soft);
  font:500 .74rem var(--mono); letter-spacing:.1em; text-transform:uppercase;
}
.eyebrow svg{ color:var(--green); }
.ph{ margin:.2rem 0 .8rem; }
.ph .ph-title{
  font-size:clamp(2rem,3.4vw,2.9rem) !important; font-weight:600 !important; letter-spacing:-.03em !important;
  line-height:1.05 !important; margin:1rem 0 .7rem !important; padding:0 !important; color:var(--text);
}
.hl{ color:var(--green); }
.ph-desc{ color:var(--muted); font-size:1.02rem; max-width:64ch; margin:0; }

.hero-copy .hero-title{ margin:1.1rem 0 1rem !important; padding:0 !important; line-height:1 !important; }
.hero-l1{ display:block; font-size:clamp(1.25rem,2.1vw,1.85rem); font-weight:300; letter-spacing:-.01em; color:#dbe7e0; margin-bottom:.35rem; }
.hero-l2{ display:block; font-size:clamp(2.5rem,4.6vw,4rem); font-weight:700; letter-spacing:-.035em; color:#fff; }
.stApp .hero-p{ color:var(--soft); max-width:46ch; font-size:1.02rem; margin:0 0 1.2rem !important; }

.sec{ margin:1.4rem 0 .1rem; display:flex; align-items:baseline; gap:.9rem; flex-wrap:wrap; }
.nw{ white-space:nowrap; }
.sec-k{ font:500 .78rem var(--mono); color:var(--lime); letter-spacing:.1em; }
.sec h2{ margin:0 !important; padding:0 !important; font-size:1.55rem !important; font-weight:600 !important; letter-spacing:-.02em !important; }
.sec p{ margin:0; color:var(--muted); font-size:.95rem; flex-basis:100%; }

/* ---------- Spesifikasi (angka besar) ---------- */
.specs{ display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); border:1px solid var(--line); border-radius:22px; background:var(--surface); overflow:hidden; }
.spec{ padding:1.6rem 1.6rem 1.5rem; border-right:1px solid var(--line); }
.spec:last-child{ border-right:0; }
.spec-num{ font-size:3.1rem; font-weight:600; letter-spacing:-.04em; line-height:1; }
.spec-num small{ font-size:1rem; font-weight:500; color:var(--lime); margin-left:.4rem; letter-spacing:0; }
.spec-name{ font:500 .84rem var(--mono); color:var(--green); margin-top:1rem; }
.spec-role{ font-weight:600; font-size:1.05rem; margin-top:.2rem; }
.spec-desc{ color:var(--muted); font-size:.9rem; line-height:1.55; margin-top:.45rem; }

/* ---------- Alur Alice -> Bob ---------- */
.flow{ display:grid; grid-template-columns:minmax(0,1fr) 54px minmax(0,1fr) 54px minmax(0,1fr); align-items:stretch; }
.fnode{ background:var(--surface); border:1px solid var(--line); border-radius:20px; padding:1.3rem 1.3rem 1.4rem; }
.fnode.alice{ border-color:var(--green-line); }
.fnode.pkg{ border-color:var(--violet-line); background:var(--violet-soft); }
.fnode.bob{ border-color:var(--green-line); }
.fhead{ display:flex; gap:.75rem; align-items:center; }
.fic{ width:40px; height:40px; border-radius:12px; display:grid; place-items:center; background:var(--green-soft); color:var(--green); border:1px solid var(--green-line); }
.fnode.pkg .fic{ background:var(--violet-soft); color:var(--violet); border-color:var(--violet-line); }
.fhead small{ display:block; font:500 .66rem var(--mono); letter-spacing:.12em; text-transform:uppercase; color:var(--faint); }
.fhead b{ font-size:1.1rem; font-weight:600; }
.steps{ list-style:none; margin:1.1rem 0 0; padding:0; display:grid; gap:.8rem; }
.steps li{ display:flex; gap:.75rem; align-items:flex-start; color:var(--soft); font-size:.92rem; line-height:1.45; }
.steps i{ flex:none; width:24px; height:24px; border-radius:50%; border:1px solid var(--green-line); color:var(--green); font:500 .72rem var(--mono); display:grid; place-items:center; font-style:normal; background:var(--green-soft); }
.steps li.done i{ background:var(--green); color:#04140b; border-color:var(--green); }
.fnode.pkg .steps i{ border-color:var(--violet-line); color:var(--violet); background:var(--violet-soft); }
.steps li small{ display:block; color:var(--muted); font-size:.8rem; }
.flink{ position:relative; display:flex; align-items:center; justify-content:center; }
.flink::before{ content:""; position:absolute; left:4px; right:4px; top:50%; height:1px; background:repeating-linear-gradient(90deg,var(--green-line) 0 6px,transparent 6px 12px); }
.flink::after{ content:""; position:absolute; right:2px; top:calc(50% - 4px); width:8px; height:8px; border-top:1px solid var(--green); border-right:1px solid var(--green); transform:rotate(45deg); }

/* ---------- Baris status ---------- */
.srows{ display:grid; gap:0; }
.srow{ display:flex; align-items:center; gap:.8rem; padding:.85rem 0; border-bottom:1px solid var(--line); }
.srow:last-child{ border-bottom:0; padding-bottom:0; }
.srow:first-child{ padding-top:0; }
.srow .sl{ flex:1; color:var(--soft); font-size:.94rem; }
.srow .sv{ font-weight:600; font-size:.9rem; }

/* ---------- Banner, badge, daftar cek ---------- */
.banner{ display:flex; gap:1rem; align-items:flex-start; padding:1.1rem 1.2rem; border-radius:18px; border:1px solid; }
.banner .b-ic{ flex:none; width:40px; height:40px; border-radius:12px; display:grid; place-items:center; }
.b-t{ font-weight:600; font-size:1rem; line-height:1.3; }
.b-d{ color:var(--soft); font-size:.92rem; margin-top:.2rem; line-height:1.55; }
.banner.ok{ background:var(--green-soft); border-color:var(--green-line); }
.banner.ok .b-ic{ background:rgba(47,224,138,.16); color:var(--green); } .banner.ok .b-t{ color:var(--green); }
.banner.err{ background:var(--red-soft); border-color:var(--red-line); }
.banner.err .b-ic{ background:rgba(255,107,107,.16); color:var(--red); } .banner.err .b-t{ color:var(--red); }
.banner.warn{ background:var(--amber-soft); border-color:var(--amber-line); }
.banner.warn .b-ic{ background:rgba(246,194,91,.16); color:var(--amber); } .banner.warn .b-t{ color:var(--amber); }
.banner.info{ background:var(--violet-soft); border-color:var(--violet-line); }
.banner.info .b-ic{ background:rgba(161,147,255,.16); color:var(--violet); } .banner.info .b-t{ color:var(--violet); }
.banner.big{ padding:1.4rem 1.5rem; }
.banner.big .b-ic{ width:58px; height:58px; border-radius:16px; }
.banner.big .b-t{ font-size:1.7rem; font-weight:700; letter-spacing:-.02em; }
.banner.big .b-d{ font-size:.98rem; }

.badge{ display:inline-flex; align-items:center; gap:.35rem; padding:.2rem .7rem; border-radius:999px; font:600 .7rem var(--font); letter-spacing:.06em; border:1px solid; white-space:nowrap; text-transform:uppercase; }
.badge.ok{ color:var(--green); background:var(--green-soft); border-color:var(--green-line); }
.badge.err{ color:var(--red); background:var(--red-soft); border-color:var(--red-line); }
.badge.warn{ color:var(--amber); background:var(--amber-soft); border-color:var(--amber-line); }
.badge.info{ color:var(--violet); background:var(--violet-soft); border-color:var(--violet-line); }
.badge.mute{ color:var(--muted); background:transparent; border-color:var(--line-strong); }

.checks{ list-style:none; margin:0; padding:0; border:1px solid var(--line); border-radius:18px; overflow:hidden; background:var(--surface); }
.checks li{ display:flex; align-items:center; gap:.9rem; padding:.95rem 1.15rem; border-bottom:1px solid var(--line); }
.checks li:last-child{ border-bottom:0; }
.ck{ flex:none; width:30px; height:30px; border-radius:50%; display:grid; place-items:center; }
.checks li.ok .ck{ background:rgba(47,224,138,.14); color:var(--green); }
.checks li.bad .ck{ background:rgba(255,107,107,.14); color:var(--red); }
.checks .ct{ flex:1; min-width:0; }
.checks b{ display:block; font-weight:600; font-size:.95rem; }
.checks small{ color:var(--muted); font-size:.82rem; line-height:1.4; display:block; }

/* ---------- Data ringkas ---------- */
.kv{ display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:1px; background:var(--line); border:1px solid var(--line); border-radius:14px; overflow:hidden; margin:0; }
.kv.one{ grid-template-columns:minmax(0,1fr); }
.kv > div{ background:var(--surface); padding:.8rem 1rem; }
.kv dt{ margin:0; font:500 .68rem var(--mono); letter-spacing:.1em; text-transform:uppercase; color:var(--faint); }
.kv dd{ margin:.25rem 0 0; font-weight:500; word-break:break-word; }
.kv > div:last-child:nth-child(odd){ grid-column:1 / -1; }
.kv dd.mono{ font-family:var(--mono); font-size:.92rem; }

.rec{ border:1px solid var(--green-line); border-radius:20px; background:var(--surface); overflow:hidden; }
.rec-top{ display:flex; gap:1rem; align-items:center; padding:1.2rem 1.3rem; border-bottom:1px solid var(--line); }
.avatar{ flex:none; width:48px; height:48px; border-radius:50%; display:grid; place-items:center; font-weight:600; color:var(--green); background:var(--green-soft); border:1px solid var(--green-line); }
.rec-name{ font-size:1.15rem; font-weight:600; line-height:1.2; }
.rec-nim{ font:400 .85rem var(--mono); color:var(--muted); margin-top:.15rem; }
.rec .kv{ border:0; border-radius:0; }
.rec-head{ font:500 .68rem var(--mono); letter-spacing:.12em; text-transform:uppercase; color:var(--faint); margin:.2rem 0 .55rem; }

.outline{ display:grid; gap:0; border:1px solid var(--line); border-radius:14px; overflow:hidden; }
.outline > div{ display:flex; justify-content:space-between; gap:1rem; padding:.7rem 1rem; border-bottom:1px solid var(--line); background:var(--surface); }
.outline > div:last-child{ border-bottom:0; }
.outline code{ font:500 .84rem var(--mono); color:var(--green); background:transparent; padding:0; }
.outline span{ color:var(--muted); font-size:.84rem; text-align:right; }

.empty{ text-align:center; border:1px dashed var(--line-strong); border-radius:24px; padding:3.2rem 1.5rem 2.8rem; background:var(--surface); }
.empty-ic{ width:58px; height:58px; margin:0 auto 1.1rem; border-radius:18px; display:grid; place-items:center; background:var(--green-soft); color:var(--green); border:1px solid var(--green-line); }
.empty h3{ margin:0 0 .45rem !important; padding:0 !important; font-size:1.3rem !important; font-weight:600 !important; }
.empty p{ color:var(--muted); max-width:46ch; margin:0 auto; }

.tnum{ font:500 .8rem var(--mono); color:var(--lime); letter-spacing:.1em; }
.tcard-h{ font-size:1.2rem; font-weight:600; letter-spacing:-.01em; margin:.2rem 0 .5rem; }
.tcard-p{ color:var(--muted); font-size:.93rem; margin:0 0 1rem; }
.tally{ display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); border:1px solid var(--line); border-radius:18px; overflow:hidden; background:var(--surface); }
.tally > div{ padding:1.1rem 1.3rem; border-right:1px solid var(--line); }
.tally > div:last-child{ border-right:0; }
.tally b{ display:block; font-size:2rem; font-weight:600; letter-spacing:-.03em; line-height:1.1; }
.tally span{ color:var(--muted); font-size:.82rem; }
.tally .good b{ color:var(--green); } .tally .bad b{ color:var(--red); }

/* ---------- Kode / JSON ---------- */
[data-testid="stCode"]{ border-radius:14px; }
[data-testid="stCode"] pre{ background:var(--bg-2) !important; border:1px solid var(--line); border-radius:14px; padding:1rem 1.1rem !important; }
[data-testid="stCode"] code, [data-testid="stCode"] pre{ font-family:var(--mono) !important; font-size:.8rem !important; line-height:1.65 !important; }

/* ---------- Tab & expander ---------- */
[data-baseweb="tab-list"]{ gap:.3rem; border-bottom:1px solid var(--line); }
button[data-baseweb="tab"]{ background:transparent; color:var(--muted); padding:.65rem 1rem; font-weight:500; }
button[data-baseweb="tab"][aria-selected="true"]{ color:var(--text); }
[data-baseweb="tab-highlight"]{ background:var(--green) !important; height:2px !important; }
[data-baseweb="tab-border"]{ display:none; }
[data-testid="stExpander"]{ border:1px solid var(--line); border-radius:14px; background:transparent; }

/* ---------- Visual hero ---------- */
.hv{ display:block; width:100%; max-width:470px; height:auto; margin:0 auto; }
.hv .ring{ fill:none; stroke:var(--green); opacity:.2; }
.hv .ring-d{ fill:none; stroke:var(--green); opacity:.35; stroke-dasharray:2 8; transform-box:fill-box; transform-origin:center; animation:hvspin 70s linear infinite; }
.hv .spoke{ stroke:var(--green-line); stroke-width:1; fill:none; }
.hv .trace{ stroke:rgba(47,224,138,.25); stroke-width:1; fill:none; }
.hv .tdot{ fill:var(--green); opacity:.7; }
.hv .core{ fill:#0a1913; stroke:var(--green); stroke-width:1.5; }
.hv .core-glow{ fill:rgba(47,224,138,.08); }
.hv .sat{ fill:#0c1913; stroke:rgba(255,255,255,.16); }
.hv .satc{ fill:var(--green-soft); stroke:var(--green-line); }
.hv .tick{ stroke:var(--green); fill:none; stroke-width:1.6; stroke-linecap:round; stroke-linejoin:round; }
.hv .t1{ fill:var(--text); font:600 13px var(--font); }
.hv .t2{ fill:var(--muted); font:400 10.5px var(--font); letter-spacing:.04em; }
@keyframes hvspin{ to{ transform:rotate(360deg); } }
@media (prefers-reduced-motion:reduce){ .hv .ring-d{ animation:none; } }

/* ---------- Transparansi dan demonstrasi ---------- */
.crypto-grid{ display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:1rem; }
.crypto-card{ border:1px solid var(--line); border-radius:18px; background:var(--surface); padding:1.1rem; }
.crypto-card.ok{ border-color:var(--green-line); }
.crypto-card.info{ border-color:var(--violet-line); }
.crypto-card.warn{ border-color:var(--amber-line); }
.crypto-card-head{ display:flex; justify-content:space-between; align-items:center; gap:.8rem; margin-bottom:.8rem; }
.crypto-card h3{ margin:0; font-size:1rem; }
.crypto-card p{ color:var(--muted); font-size:.88rem; }
.code-block{ max-height:250px; overflow:auto; }
.compare-grid{ display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:1rem; }
.compare-panel{ border:1px solid var(--line); border-radius:18px; background:var(--surface); padding:1.1rem; min-width:0; }
.compare-panel.before{ border-color:var(--green-line); }
.compare-panel.after{ border-color:var(--violet-line); }
.compare-title{ font:600 .78rem var(--mono); letter-spacing:.08em; text-transform:uppercase; margin-bottom:.7rem; }
.copy-wrap{ display:flex; justify-content:flex-end; margin:.35rem 0; }
.copy-button{ min-height:38px !important; border-radius:999px; border:1px solid var(--line-strong); background:var(--surface-2); color:var(--text); padding:.35rem .85rem; cursor:pointer; }
.copy-button:hover{ border-color:var(--green); color:var(--green); }
.glossary{ display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); border:1px solid var(--line); border-radius:18px; overflow:hidden; }
.glossary-row{ display:grid; grid-template-columns:minmax(120px,.7fr) 1.5fr; gap:1rem; padding:.9rem 1.1rem; border-bottom:1px solid var(--line); border-right:1px solid var(--line); background:var(--surface); }
.glossary-row:nth-child(even){ border-right:0; }
.glossary-row code{ color:var(--green); background:transparent; }
.glossary-row span{ color:var(--soft); }
.demo-step{ display:grid; grid-template-columns:48px minmax(0,1fr); gap:.9rem; padding:1rem 0; border-bottom:1px solid var(--line); }
.demo-step:last-child{ border-bottom:0; }
.demo-number{ width:40px; height:40px; border-radius:50%; display:grid; place-items:center; background:var(--green-soft); border:1px solid var(--green-line); color:var(--green); font:600 .84rem var(--mono); }
.demo-step h3{ margin:.1rem 0 .25rem; font-size:1.05rem; }
.demo-step p{ margin:0; color:var(--muted); }

/* ---------- Responsif ---------- */
.st-key-hero-actions [data-testid="stHorizontalBlock"]{ flex-wrap:wrap; gap:.7rem; }
.st-key-hero-actions [data-testid="stColumn"]{ flex:1 1 190px; min-width:190px; }
@media (max-width:1120px){
  .st-key-hero > [data-testid="stLayoutWrapper"] > [data-testid="stHorizontalBlock"]{ flex-wrap:wrap; }
  .st-key-hero > [data-testid="stLayoutWrapper"] > [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]{
    width:100% !important; flex:1 1 100% !important; min-width:100% !important; }
  .hv{ max-width:360px; }
}
@media (max-width:1180px){
  .flow{ grid-template-columns:minmax(0,1fr); }
  .flink{ height:40px; }
  .flink::before{ left:50%; right:auto; top:4px; bottom:4px; width:1px; height:auto; background:repeating-linear-gradient(180deg,var(--green-line) 0 6px,transparent 6px 12px); }
  .flink::after{ right:auto; left:calc(50% - 4px); top:auto; bottom:2px; transform:rotate(135deg); }
}
@media (max-width:1000px){
  .specs{ grid-template-columns:minmax(0,1fr); }
  .spec{ border-right:0; border-bottom:1px solid var(--line); } .spec:last-child{ border-bottom:0; }
}
@media (max-width:760px){
  .block-container{ padding:1.4rem 1rem 3rem; }
  .st-key-hero{ padding:1.5rem 1.2rem; }
  .kv{ grid-template-columns:minmax(0,1fr); }
  .tally{ grid-template-columns:minmax(0,1fr); } .tally > div{ border-right:0; border-bottom:1px solid var(--line); }
  .crypto-grid,.compare-grid,.glossary{ grid-template-columns:minmax(0,1fr); }
  .glossary-row{ grid-template-columns:minmax(110px,.7fr) 1.5fr; border-right:0; }
}
"""


def inject_theme() -> None:
    """Menyuntikkan CSS tema ke halaman Streamlit."""
    st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)