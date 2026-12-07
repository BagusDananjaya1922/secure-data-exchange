"""Komponen UI Secure Data Exchange.

Semua fungsi di sini hanya menghasilkan tampilan. Tidak ada logika
kriptografi, dan tidak ada nilai kunci yang pernah diterima atau ditampilkan.
Teks yang berasal dari pengguna (nama, NIM, dll.) selalu di-escape sebelum
masuk ke HTML.
"""

from __future__ import annotations

import html as _html
import inspect
from datetime import date
from typing import Any, Iterable

import streamlit as st

# ---------------------------------------------------------------------------
# Utilitas dasar
# ---------------------------------------------------------------------------


def _stretch_kwargs() -> dict:
    """Lebar penuh untuk tombol; kompatibel lintas versi Streamlit."""
    if "width" in inspect.signature(st.button).parameters:
        return {"width": "stretch"}
    return {"use_container_width": True}


STRETCH = _stretch_kwargs()


class Raw(str):
    """Penanda: string ini sudah berisi HTML aman dan tidak perlu di-escape."""


def esc(value: Any) -> str:
    return value if isinstance(value, Raw) else _html.escape(str(value))


def _collapse(markup: str) -> str:
    # Markdown menganggap baris berindentasi sebagai blok kode, sehingga
    # HTML dirapatkan menjadi satu baris sebelum dirender.
    return "".join(line.strip() for line in markup.splitlines())


def render(markup: str) -> None:
    st.markdown(_collapse(markup), unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Ikon (gaya garis, konsisten 24x24)
# ---------------------------------------------------------------------------

_ICONS = {
    "shield": '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/>',
    "shield-check": '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/><path d="m9 12 2 2 4-4"/>',
    "shield-x": '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/><path d="m14.5 9.5-5 5"/><path d="m9.5 9.5 5 5"/>',
    "lock": '<rect width="18" height="11" x="3" y="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>',
    "send": '<path d="m22 2-7 20-4-9-9-4Z"/><path d="M22 2 11 13"/>',
    "inbox": '<polyline points="22 12 16 12 14 15 10 15 8 12 2 12"/><path d="M5.45 5.11 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z"/>',
    "flask": '<path d="M10 2v7.527a2 2 0 0 1-.211.896L4.72 20.55a1 1 0 0 0 .9 1.45h12.76a1 1 0 0 0 .9-1.45l-5.069-10.127A2 2 0 0 1 14 9.527V2"/><path d="M8.5 2h7"/><path d="M7 16h10"/>',
    "key": '<path d="M2.586 17.414A2 2 0 0 0 2 18.828V21a1 1 0 0 0 1 1h3a1 1 0 0 0 1-1v-1a1 1 0 0 1 1-1h1a1 1 0 0 0 1-1v-1a1 1 0 0 1 1-1h.172a2 2 0 0 0 1.414-.586l.814-.814a6.5 6.5 0 1 0-4-4z"/><circle cx="16.5" cy="7.5" r=".5" fill="currentColor"/>',
    "check": '<path d="M20 6 9 17l-5-5"/>',
    "x": '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>',
    "check-circle": '<circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/>',
    "x-circle": '<circle cx="12" cy="12" r="10"/><path d="m15 9-6 6"/><path d="m9 9 6 6"/>',
    "alert": '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"/><path d="M12 9v4"/><path d="M12 17h.01"/>',
    "package": '<path d="m7.5 4.27 9 5.15"/><path d="M21 8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16Z"/><path d="m3.3 7 8.7 5 8.7-5"/><path d="M12 22V12"/>',
    "user": '<path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>',
    "hash": '<line x1="4" x2="20" y1="9" y2="9"/><line x1="4" x2="20" y1="15" y2="15"/><line x1="10" x2="8" y1="3" y2="21"/><line x1="16" x2="14" y1="3" y2="21"/>',
    "info": '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/>',
    "menu_book": '<path d="M12 7v14"/><path d="M3 18V5a2 2 0 0 1 2-2h3a4 4 0 0 1 4 4 4 4 0 0 1 4-4h3a2 2 0 0 1 2 2v13a2 2 0 0 1-2 2h-4a3 3 0 0 0-3 2 3 3 0 0 0-3-2H5a2 2 0 0 1-2-2z"/>',
}


def icon(name: str, size: int = 18) -> Raw:
    return Raw(
        f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
        'stroke="currentColor" stroke-width="1.75" stroke-linecap="round" '
        f'stroke-linejoin="round" aria-hidden="true">{_ICONS[name]}</svg>'
    )


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------


def brand() -> None:
    render(
        """
        <div class="brand">
          <svg width="38" height="38" viewBox="0 0 38 38" fill="none" aria-hidden="true">
            <path d="M19 3.5 31 8v9.2c0 7.6-5 12.6-12 15.3C12 29.8 7 24.8 7 17.2V8z"
                  stroke="#2fe08a" stroke-width="1.6" stroke-linejoin="round" fill="rgba(47,224,138,.08)"/>
            <circle cx="19" cy="16" r="3.2" stroke="#2fe08a" stroke-width="1.6"/>
            <path d="M19 19.2V25" stroke="#2fe08a" stroke-width="1.6" stroke-linecap="round"/>
            <path d="M7 13H2.5M31 13h4.5" stroke="#d9f56b" stroke-width="1.3" stroke-linecap="round"/>
            <circle cx="2" cy="13" r="1.2" fill="#d9f56b"/><circle cx="36" cy="13" r="1.2" fill="#d9f56b"/>
          </svg>
          <div>
            <div class="brand-name">Secure Data <em>Exchange</em></div>
            <div class="brand-sub">AES · SHA · RSA</div>
          </div>
        </div>
        """
    )


def side_label(text: str) -> None:
    render(f'<div class="side-label">{esc(text)}</div>')


def side_methods() -> None:
    render(
        """
        <div class="side-block">
          <div class="side-label">Metode kriptografi</div>
          <div class="chips">
            <span class="chip">AES-256-GCM</span>
            <span class="chip">SHA-256</span>
            <span class="chip">RSA-PSS 2048</span>
          </div>
        </div>
        """
    )


def key_status(available: bool) -> None:
    tone, title, sub = (
        ("ok", "Kunci tersedia", "AES-256 · RSA-2048")
        if available
        else ("bad", "Kunci tidak ditemukan", "Periksa folder keys/")
    )
    render(
        f"""
        <div class="side-block">
          <div class="side-status"><i class="dot {tone}"></i>
            <div><b>{title}</b><small>{sub}</small></div></div>
        </div>
        """
    )


# ---------------------------------------------------------------------------
# Judul & seksi
# ---------------------------------------------------------------------------


def eyebrow(icon_name: str, text: str) -> str:
    return f'<span class="eyebrow">{icon(icon_name, 14)}{esc(text)}</span>'


def page_header(icon_name: str, label: str, title: str, highlight: str, description: str) -> None:
    render(
        f"""
        <div class="ph">
          {eyebrow(icon_name, label)}
          <h1 class="ph-title">{esc(title)} <span class="hl">{esc(highlight)}</span></h1>
          <p class="ph-desc">{esc(description)}</p>
        </div>
        """
    )


def section(number: str, title: str, description: str = "") -> None:
    desc = f"<p>{esc(description)}</p>" if description else ""
    num = f'<span class="sec-k">{esc(number)}</span>' if number else ""
    render(f'<div class="sec">{num}<h2>{esc(title)}</h2>{desc}</div>')


def card_title(title: str, badge_html: str = "") -> str:
    return f'<div class="card-title"><h3>{esc(title)}</h3>{badge_html}</div>'


# ---------------------------------------------------------------------------
# Status, banner, badge
# ---------------------------------------------------------------------------

_BANNER_ICON = {"ok": "check-circle", "err": "x-circle", "warn": "alert", "info": "info"}


def badge(text: str, tone: str = "mute") -> Raw:
    return Raw(f'<span class="badge {tone}">{esc(text)}</span>')


def banner(tone: str, title: str, text: str = "", icon_name: str | None = None, big: bool = False) -> None:
    ic = icon(icon_name or _BANNER_ICON[tone], 28 if big else 20)
    body = f'<div class="b-d">{esc(text)}</div>' if text else ""
    cls = "banner big" if big else "banner"
    render(f'<div class="{cls} {tone}"><div class="b-ic">{ic}</div><div><div class="b-t">{esc(title)}</div>{body}</div></div>')


def check_list(rows: Iterable[tuple[str, bool, str]]) -> None:
    """rows: (judul, lolos?, keterangan)."""
    items = []
    for title, ok, detail in rows:
        state = "ok" if ok else "bad"
        mark = icon("check" if ok else "x", 16)
        label = badge("Valid", "ok") if ok else badge("Tidak valid", "err")
        items.append(
            f'<li class="{state}"><span class="ck">{mark}</span>'
            f'<div class="ct"><b>{esc(title)}</b><small>{esc(detail)}</small></div>{label}</li>'
        )
    render(f'<ul class="checks">{"".join(items)}</ul>')


def status_rows(rows: Iterable[tuple[str, str, str]]) -> str:
    """rows: (label, nilai, tone: ok|bad|idle|info)."""
    out = []
    for label, value, tone in rows:
        dot = {"ok": "ok", "bad": "bad"}.get(tone, "")
        out.append(f'<div class="srow"><i class="dot {dot}"></i><span class="sl">{esc(label)}</span><span class="sv">{esc(value)}</span></div>')
    return f'<div class="srows">{"".join(out)}</div>'


def empty_state(icon_name: str, title: str, text: str) -> None:
    render(f'<div class="empty"><div class="empty-ic">{icon(icon_name, 26)}</div><h3>{esc(title)}</h3><p>{esc(text)}</p></div>')


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------


def kv(pairs: Iterable[tuple[str, Any]], one_column: bool = False, mono_keys: tuple[str, ...] = ()) -> str:
    cells = []
    for label, value in pairs:
        cls = ' class="mono"' if label in mono_keys else ""
        cells.append(f"<div><dt>{esc(label)}</dt><dd{cls}>{esc(value)}</dd></div>")
    return f'<dl class="kv{" one" if one_column else ""}">{"".join(cells)}</dl>'


_MONTHS = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
           "Agustus", "September", "Oktober", "November", "Desember"]


def format_date(iso_value: Any) -> str:
    try:
        d = date.fromisoformat(str(iso_value))
        return f"{d.day} {_MONTHS[d.month - 1]} {d.year}"
    except ValueError:
        return str(iso_value)


_STATUS_TONE = {"Hadir": "ok", "Izin": "info", "Sakit": "warn", "Alpha": "err"}


def attendance_record(data: dict) -> None:
    """Kartu data presensi. Hanya menampilkan data hasil verifikasi nyata."""
    nama = str(data.get("nama", "-"))
    initials = "".join(part[0] for part in nama.split()[:2]).upper() or "?"
    status = str(data.get("status", "-"))
    known = {"nim", "nama", "mata_kuliah", "tanggal", "status"}
    pairs = [
        ("Mata kuliah", data.get("mata_kuliah", "-")),
        ("Tanggal", format_date(data.get("tanggal", "-"))),
        ("Status kehadiran", Raw(badge(status, _STATUS_TONE.get(status, "mute")))),
    ]
    pairs += [(str(k).replace("_", " ").capitalize(), v) for k, v in data.items() if k not in known]
    render(
        f"""
        <div class="rec-head">Data presensi terverifikasi</div>
        <div class="rec">
          <div class="rec-top">
            <div class="avatar">{esc(initials)}</div>
            <div><div class="rec-name">{esc(nama)}</div><div class="rec-nim">NIM {esc(data.get("nim", "-"))}</div></div>
          </div>
          {kv(pairs)}
        </div>
        """
    )


def _describe(value: Any) -> str:
    if isinstance(value, str):
        return f"teks · {len(value)} karakter"
    if isinstance(value, dict):
        return f"objek · {len(value)} field"
    if isinstance(value, (list, tuple)):
        return f"daftar · {len(value)} item"
    return type(value).__name__


def package_outline(package: dict) -> None:
    """Struktur paket (nama field + ukuran). Nilai field tidak ditampilkan."""
    rows = []
    for key, value in package.items():
        rows.append(f"<div><code>{esc(key)}</code><span>{esc(_describe(value))}</span></div>")
        if isinstance(value, dict):
            for sub_key, sub_value in value.items():
                rows.append(f"<div><code>{esc(key)}.{esc(sub_key)}</code><span>{esc(_describe(sub_value))}</span></div>")
    render(f'<div class="outline">{"".join(rows)}</div>')


# ---------------------------------------------------------------------------
# Alur Alice -> Bob
# ---------------------------------------------------------------------------


def flow_diagram() -> None:
    def node(cls: str, ic: str, role: str, name: str, steps: list[tuple[str, Any]]) -> str:
        items = "".join(f"<li><i>{n}</i><div>{esc(t)}</div></li>" for n, t in steps)
        return (
            f'<div class="fnode {cls}"><div class="fhead"><span class="fic">{icon(ic, 20)}</span>'
            f"<div><small>{esc(role)}</small><b>{esc(name)}</b></div></div>"
            f'<ol class="steps">{items}</ol></div>'
        )

    alice = node("alice", "send", "Pengirim", "Alice", [
        ("1", Raw('Hash data presensi dengan <span class="nw">SHA-256</span>')),
        ("2", Raw('Tanda tangan digital <span class="nw">RSA-PSS</span>')),
        ("3", Raw('Enkripsi dengan <span class="nw">AES-256-GCM</span>')),
    ])
    pkg = node("pkg", "package", "Dalam perjalanan", "Paket terenkripsi", [
        ("·", "Isi presensi tidak terbaca"),
        ("·", "Tag GCM mendeteksi perubahan ciphertext"),
        ("·", "Dikemas sebagai JSON"),
    ])
    bob = node("bob", "inbox", "Penerima", "Bob", [
        ("4", "Dekripsi dan periksa tag autentikasi"),
        ("5", Raw('Verifikasi hash <span class="nw">SHA-256</span>')),
        ("6", "Verifikasi tanda tangan RSA"),
    ])
    render(f'<div class="flow">{alice}<div class="flink"></div>{pkg}<div class="flink"></div>{bob}</div>')


def pipeline_steps(done: bool) -> str:
    """Pelacak 3 langkah pengiriman. 'done' = paket sudah dibuat pada sesi ini."""
    def li(num: str, title: str, sub: str) -> str:
        mark = icon("check", 13) if done else num
        return f'<li class="{"done" if done else ""}"><i>{mark}</i><div>{esc(title)}<small>{esc(sub)}</small></div></li>'

    return (
        '<ol class="steps">'
        + li("1", "SHA-256", "Hash dihitung dari data presensi")
        + li("2", "RSA-PSS", "Hash ditandatangani dengan kunci privat Alice")
        + li("3", "AES-256-GCM", "Payload dienkripsi menjadi paket")
        + "</ol>"
    )


# ---------------------------------------------------------------------------
# Hero
# ---------------------------------------------------------------------------


def hero_copy() -> None:
    render(
        f"""
        <div class="hero-copy">
          {eyebrow("shield-check", "Simulasi keamanan informasi")}
          <h1 class="hero-title"><span class="hero-l1">Secure Data Exchange</span>
            <span class="hero-l2">Presensi <span class="hl">aman.</span></span></h1>
          <p class="hero-p">Simulasi pengiriman data presensi mahasiswa dengan perlindungan enkripsi, integritas, dan tanda tangan digital.</p>
        </div>
        """
    )


def hero_visual() -> None:
    """Diagram hub-and-spoke: inti keamanan dengan tiga algoritma."""

    def sat(x: int, y: int, name: str, role: str) -> str:
        cy = y + 23
        return (
            f'<rect class="sat" x="{x}" y="{y}" width="150" height="46" rx="23"/>'
            f'<circle class="satc" cx="{x + 25}" cy="{cy}" r="10"/>'
            f'<path class="tick" d="M{x + 20.5} {cy} l3 3 l5.5 -6"/>'
            f'<text class="t1" x="{x + 45}" y="{cy - 2}">{name}</text>'
            f'<text class="t2" x="{x + 45}" y="{cy + 12}">{role}</text>'
        )

    render(
        f"""
        <svg class="hv" viewBox="0 0 480 420" role="img" aria-label="Diagram AES, SHA-256, dan RSA mengamankan data presensi">
          <circle class="ring" cx="240" cy="210" r="88"/>
          <circle class="ring-d" cx="240" cy="210" r="128"/>
          <circle class="ring" cx="240" cy="210" r="168"/>
          <path class="trace" d="M0 118H64L92 146H150"/><circle class="tdot" cx="3" cy="118" r="3"/>
          <path class="trace" d="M480 104H410L384 130H334"/><circle class="tdot" cx="477" cy="104" r="3"/>
          <path class="trace" d="M0 268H40L62 290"/><circle class="tdot" cx="3" cy="268" r="3"/>
          <path class="trace" d="M480 262H446L424 284"/><circle class="tdot" cx="477" cy="262" r="3"/>
          <line class="spoke" x1="240" y1="210" x2="240" y2="67"/>
          <line class="spoke" x1="240" y1="210" x2="106" y2="322"/>
          <line class="spoke" x1="240" y1="210" x2="374" y2="322"/>
          <circle class="core-glow" cx="240" cy="210" r="74"/>
          <circle class="core" cx="240" cy="210" r="52"/>
          <g transform="translate(221 191) scale(1.58)" fill="none" stroke="#2fe08a" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
            <rect width="18" height="11" x="3" y="11" rx="2" ry="2"/>
            <path d="M7 11V7a5 5 0 0 1 10 0v4"/>
          </g>
          {sat(165, 21, "AES-256-GCM", "KERAHASIAAN")}
          {sat(31, 299, "SHA-256", "INTEGRITAS")}
          {sat(299, 299, "RSA-PSS", "KEASLIAN")}
        </svg>
        """
    )


def spec_strip() -> None:
    cells = [
        ("256", "bit", "AES-256-GCM", "Kerahasiaan", "Mengenkripsi payload presensi dan menambahkan tag autentikasi, sehingga perubahan pada ciphertext langsung terdeteksi."),
        ("256", "bit", "SHA-256", "Integritas", "Sidik jari data presensi. Perubahan sekecil apa pun membuat hash tidak lagi cocok."),
        ("2048", "bit", "RSA-PSS", "Keaslian", "Tanda tangan digital Alice yang diverifikasi Bob untuk memastikan data benar-benar berasal dari pengirim."),
    ]
    html_cells = "".join(
        f'<div class="spec"><div class="spec-num">{num}<small>{unit}</small></div>'
        f'<div class="spec-name">{esc(name)}</div><div class="spec-role">{esc(role)}</div>'
        f'<div class="spec-desc">{esc(desc)}</div></div>'
        for num, unit, name, role, desc in cells
    )
    render(f'<div class="specs">{html_cells}</div>')


def tally(total: int, passed: int, failed: int) -> None:
    render(
        f"""
        <div class="tally">
          <div><b>{total}</b><span>Pengujian dijalankan</span></div>
          <div class="good"><b>{passed}</b><span>Lulus</span></div>
          <div class="bad"><b>{failed}</b><span>Gagal atau error</span></div>
        </div>
        """
    )


def copy_button(label: str, value: str, key: str) -> None:
    """Tombol salin berbasis Clipboard API dengan nilai yang sudah di-escape."""
    escaped = esc(value).replace("\\", "\\\\").replace("'", "\\'")
    render(
        f"""
        <div class="copy-wrap">
          <button class="copy-button" type="button" id="{esc(key)}"
            onclick="navigator.clipboard.writeText('{escaped}')">
            {esc(label)}
          </button>
        </div>
        """
    )


def crypto_card(title: str, algorithm: str, value: str, explanation: str, tone: str = "info") -> None:
    render(
        f"""
        <div class="crypto-card {tone}">
          <div class="crypto-card-head">
            <h3>{esc(title)}</h3>{badge(algorithm, "ok" if tone == "ok" else "info")}
          </div>
          <p>{esc(explanation)}</p>
        </div>
        """
    )
    st.code(value, language="text", wrap_lines=True)


def plaintext_ciphertext_comparison(attendance_json: str, ciphertext: str) -> None:
    render(
        f"""
        <div class="compare-grid">
          <div class="compare-panel before">
            <div class="compare-title">SEBELUM — Plaintext</div>
          </div>
          <div class="compare-panel after">
            <div class="compare-title">SESUDAH — Ciphertext</div>
          </div>
        </div>
        """
    )
    before, after = st.columns(2, gap="medium")
    with before:
        st.code(attendance_json, language="json", wrap_lines=True)
    with after:
        st.code(ciphertext, language="text", wrap_lines=True)


def glossary(rows: Iterable[tuple[str, str]]) -> None:
    items = "".join(
        f'<div class="glossary-row"><code>{esc(term)}</code><span>{esc(description)}</span></div>'
        for term, description in rows
    )
    render(f'<div class="glossary">{items}</div>')