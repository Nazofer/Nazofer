"""Write dark_mode.svg and light_mode.svg. A daily GitHub Action runs it to keep Uptime current. Stdlib only."""
import calendar
import html
from datetime import date, datetime, timezone

BIRTHDAY = date(2004, 2, 2)
W = 56  # info column width in characters

ART = r"""
              .-=+#%#@@@#**+-
           +@@@@@@@%#@@@@%@@%-
         :@@%@##@@@#%%@@#*%+=+*
         @@@@@@@%@##@***=*+==:++
        .@@@@%#++===-.::..: -:-+
        +@@@*==-..            ==
        -@@%*+==-:.            +
         @@%*+=====-   ...     =
         @@**%%#++*@#-  =*+-:  -
        %@@**+**=:.+@=  -=- :  +
        @%%*+=:::. =@+         =
        @@@+*++-. -%@=   -     :
         @@*#%+-.-%@*+-. :+.
            @@*:-%#+: ..: -=
            -@#= -@*:. .: .
             @@##..+=-=.
             #@%@#.       :
             -@##@@*==-:.
           :=+%++*@@+.           :-
          -@@@#+-  :          =@@@@#-
     -+#@@@@@@@@@#++==:...::--#%*+*#%@@%*+-.
+#@@@@@@@@@@@@@@@@@@@@@@@@@@@@%####*****#@@@
@@@%%@@@@@@@@%@@@%%%%%#%##****##**#%%**#%%##
%%@%%%%%@@@@@@%%%@%%%%%%%########%%%#*#%%%%%
"""

INFO = [
    ("OS", "macOS"),
    ("Uptime", None),  # filled in at run time
    ("Host", "Infinum"),
    ("Kernel", "Frontend Engineer"),
    ("IDE", "Claude Code, T3 Code, Zed"),
    None,
    ("Languages.Programming", "Python, JavaScript, TypeScript"),
    ("Languages.Real", "Ukrainian, English"),
    ("Hobbies", "Bouldering, Karting"),
    None,
    "Contact",
    ("Email", "nazofferon@gmail.com"),
    ("LinkedIn", "in/nazar-vovk"),
]

THEMES = {
    "dark": dict(bg="#0d1117", border="#30363d", art="#8b949e", head="#58a6ff", key="#ffa657", dots="#484f58", val="#c9d1d9"),
    "light": dict(bg="#ffffff", border="#d0d7de", art="#57606a", head="#0969da", key="#953800", dots="#afb8c1", val="#24292f"),
}


def age(b, t):
    years = t.year - b.year - ((t.month, t.day) < (b.month, b.day))
    months = (t.month - b.month - (t.day < b.day)) % 12
    if t.day >= b.day:
        days = t.day - b.day
    else:  # borrow the length of the previous month
        y, m = (t.year, t.month - 1) if t.month > 1 else (t.year - 1, 12)
        days = calendar.monthrange(y, m)[1] - b.day + t.day
    return years, months, days


def plural(n, word):
    return f"{n} {word}{'' if n == 1 else 's'}"


def span(color, text):
    return f'<tspan fill="{color}">{html.escape(text)}</tspan>'


def svg(theme, info):
    c = THEMES[theme]
    art = ART.strip("\n").splitlines()
    art_h = len(art) * 15
    rows = [("@", "nazofer@github"), None] + info
    info_h = len(rows) * 21
    h = max(art_h, info_h) + 60
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="840" height="{h}" viewBox="0 0 840 {h}" font-family="Consolas, Menlo, monospace" font-size="13px">',
        f'<rect x="0.5" y="0.5" width="839" height="{h - 1}" rx="10" fill="{c["bg"]}" stroke="{c["border"]}"/>',
    ]
    y0 = (h - art_h) // 2 + 11
    for i, line in enumerate(art):
        out.append(f'<text x="25" y="{y0 + i * 15}" fill="{c["art"]}" xml:space="preserve">{html.escape(line)}</text>')
    y0 = (h - info_h) // 2 + 15
    for i, row in enumerate(rows):
        y = y0 + i * 21
        if row is None:
            continue
        if isinstance(row, str) or row[0] == "@":  # section header
            title = f"{row[1]} " if row[0] == "@" else f"─ {row} "
            body = span(c["head"], title) + span(c["dots"], "─" * (W - 1 - len(title)))
        else:
            key, val = row
            dots = "." * max(1, W - len(key) - len(val) - 4)
            body = span(c["key"], f"{key}: ") + span(c["dots"], f"{dots} ") + span(c["val"], val)
        out.append(f'<text x="390" y="{y}" xml:space="preserve">{body}</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


def main():
    today = datetime.now(timezone.utc).date()
    y, m, d = age(BIRTHDAY, today)
    uptime = f"{plural(y, 'year')}, {plural(m, 'month')}, {plural(d, 'day')}"
    info = [("Uptime", uptime) if r and r[0] == "Uptime" else r for r in INFO]
    for theme in THEMES:
        with open(f"{theme}_mode.svg", "w", encoding="utf-8") as f:
            f.write(svg(theme, info))


if __name__ == "__main__":
    assert age(date(2004, 2, 2), date(2026, 12, 8)) == (22, 10, 6)
    assert age(date(2004, 2, 2), date(2027, 2, 1)) == (22, 11, 30)  # Jan has 31 days
    assert age(date(2004, 2, 2), date(2027, 2, 2)) == (23, 0, 0)
    main()
