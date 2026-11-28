from pathlib import Path

p = Path("www/index.html")
s = p.read_text(encoding="utf-8")

css = """<style id="roglex-security-mobile-table-v1">
@media (max-width: 700px) {
  #view table {
    display: block !important; width: 100% !important; min-width: 0 !important;
    max-width: 100% !important; overflow: visible !important; white-space: normal !important;
    border-collapse: separate !important; border-spacing: 0 !important; background: transparent !important;
  }
  #view table thead { display: none !important; }
  #view table tbody { display: grid !important; gap: 10px !important; width: 100% !important; }
  #view table tbody tr {
    display: grid !important; grid-template-columns: minmax(0, 1fr) !important;
    width: 100% !important; min-width: 0 !important; overflow: hidden !important;
    border: 1px solid #d8dbe0 !important; border-radius: 12px !important;
    background: #fff !important; box-shadow: 0 2px 8px #17191d0d !important;
  }
  #view table tbody td {
    display: grid !important; grid-template-columns: minmax(105px, 38%) minmax(0, 1fr) !important;
    gap: 10px !important; align-items: start !important; width: auto !important;
    min-width: 0 !important; max-width: 100% !important; padding: 11px 12px !important;
    white-space: normal !important; overflow-wrap: anywhere !important; word-break: normal !important;
    border: 0 !important; border-bottom: 1px solid #edf0f3 !important;
    background: #fff !important; color: #202328 !important; box-sizing: border-box !important;
  }
  #view table tbody td:last-child { border-bottom: 0 !important; }
  #view table tbody td:nth-child(1)::before { content: "Control"; }
  #view table tbody td:nth-child(2)::before { content: "Estado"; }
  #view table tbody td:nth-child(3)::before { content: "Detalle"; }
  #view table tbody td:nth-child(4)::before { content: "Acción"; }
  #view table tbody td::before {
    display: block !important; min-width: 0 !important; color: #69727d !important;
    font-size: 12px !important; line-height: 1.35 !important; font-weight: 800 !important;
    text-transform: uppercase !important; letter-spacing: .035em !important;
  }
  #view table tbody td > * { max-width: 100% !important; overflow-wrap: anywhere !important; }
}
</style>"""

if "roglex-security-mobile-table-v1" not in s:
    if "</head>" not in s:
        raise SystemExit("No se encontró </head>; no se aplicó el ajuste móvil.")
    s = s.replace("</head>", css + "\\n</head>", 1)

p.write_text(s, encoding="utf-8")
print("Tablas móviles convertidas en filas apiladas; sin tocar funciones, datos, logo, colores oficiales ni firma.")
