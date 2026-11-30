#!/usr/bin/env python3
"""Renders assets/signal.svg: a year of GitHub contributions drawn as an oscilloscope trace.

In GitHub Actions:  python3 scripts/signal.py           (needs GITHUB_TOKEN and GH_USER)
Locally:            python3 scripts/signal.py --from-json days.json
"""
import datetime
import json
import math
import os
import sys
import urllib.request

FONTS = {"300": "d09GMgABAAAAABGkAA4AAAAAIoQAABFNAAEAAQAAAAAAAAAAAAAAAAAAAAAAAAAAGhwbIBwwBmAAgSYREAq5HKtqATYCJAOBQguBQgAEIAWCVAcgGxsao6KGklaYAH+RYBuitR9sEEltumhJKxgvpOnigy6g41ojnXpsBCdLR/cy+JLwVzJCkll4vt+vnXu/+VpCxCM0r6YpvmVIRFokacg0hqhSd4fHbf1DMD6zAwtPSmAjpuSogTCQKsXAvrAuM426+uVF/4ogqG57zRE3Hj81WRJGL2kQYBxJnEiqZ9/rzPcEB7v/XwChBmwKkSWTrGRsn4omYXnSSUWTcIXUpmQYnNNk47RDdGfLxgO6K3VjhkRPU2O+tFba27J8QFcGYcgBOZebnYOdI8BnKINCEHIKSBJRtorAyRpv66pzSWEo6pKLFCrueTaGWlZrx5R4nALGH9kIiH2kKiUCiURmkMovLdQiH2lZNNpBDBvQ/F8HY/qN4CB/vNRjZlcHyD9DPZNBPp7BaQ/bMoKR0CfzAlg7H1M6zJj1A43swFELwPyi+agrs4kml2jmJanxDiy9lHGlmnqh7qDJKMr3qyCTXIpzLveo7MDjUApedWaZ174Dd+CqpOQTMntvyEHzLeQdGAORA4wwc8z8y3pED+cUYCOnU83IwUNDSaWGmpaPl5+BgokVwQUTZGZn4UZi8YVykVUWADhOzOXpT/F/ILoADAD0RIdNeJFbEv4UIZqdiaJbLMV6LSeFhcHfs1lYfdXcsr7CPYvyOBbJdnaJolSlNAHFSGnupdIVUsTlwjYdfQINzKXWieR2FjPeYoQ2iZHBTppeKhUsMEVVicVSGfaLjF2JwFHmzPpHirfLKhUDTzrELXUr5XmUqbk1Up1OJDpxIofr7Df/E3DVSPO8A/HO9Wg9Ti+YGljf2DpnJKHHmFoT0qS8fwFRJ4RaPx96xkINAxSSQTMfzENFjQEVUxs5vBKjV4NDBXA1LOlkmtzIlLmzzWmIED19PLGPKAOTxVagBdxQH4ZksyEuPUSV+Ca51gyPOciLBM4KMC8GruQ9WwxhgFUlcU0jlElKn6IAIC/CajqrGpxjEWn14+1Ji4154Hki/abRKQ+KwBQ28/gx7ZEGMBQbxlLfUfG6UxW/y702iYzuetuuVNdSSN1lnYKsmU0SUCW+24Ma8cEO6xu1XtVBOAdDXJQ4ZtBCGggSzr/EeCBBCnf3K+NdC+Tf18UbdT4sCNhSS0S+Xh8w2NnyOUioJsVpLh6ThtjVLuFltqP9aBGHplkm7wZmf6RJKlU7d96dvXapDyE2r1RiS1HUNslk9cxxZ/qq291xdQ8Sxpo0VEYtv8ANl0un2qgFqF/UtF22mLHdy7JiECkSmCdiSFdWjRCUHF1poKGK07qLpQ6NWjlpxTpNgB4780jYc4QZAXey/rGnVOOMEJys+dvMyZXX3Mva4N54Fn4t11r127rrwbxJf2Uw8ZTKQAVDtkffion4biRXKHAl01i4FrEu8pKc3aNlqN3FiKFBt0/HWqymdgmTFYxw6VX4oVvczqWbRyenuUaHgeAHZ5wxOYVe9GqUSFJ48B0EsaQn547pt7Jr6CHfFLvjMtXKUfeg/uOqre/kWZhkOG1lD1tInYC6YPS1kWv5sC+kEOfmO3LT8JnkKPhtCMfGW2b8IqXdhg9dID3nIPPiEmrWl9nIq/FTi13Pn5PcN6fDHmEerd16ZMHLgiw115ZYVwg7C4yWUV/GkbV6dt+ByDq7NDgWk/8Fffwd7uEaro87MHlEE7Cs2+E1zKp099fFzL0DFDqLEnB0OVwEkUJOyDHKs0K/XJpaNTqkQwEYWBelSZY9425ZK72uNBJqbWYFeZ7AlVRHX/DsNNU5WIPiLo3Adn4jj9MqLnnng7Wq+as4u28P6Xa9Eg8VnLo4fSTAZNInw+7sdrzUAQiFy/uqc7Gx3F8Xpi77swaxb/cHhVAqqUP2WwwBHMC5DkR4Xr+1wvlhQGcj3PhdTqmKK52jxNQ1QEpuHnaSpwlcfYhR04c66TXfJVbCPXsez8/9YYKhS6eIlBIE5fY3/W+FhWa4HV3slyUgAEy+muaogjr1O6XUFnGk2UU5YmqfpYLHJIOaBefi8KwgilJOGeU0NK9zI8vvTutOu7sAezQM7rrelnL54F3LUxSAyut0ak5mgTmoefsImMzlFofDAyAomyyg8ji2+oQjtniQrWKcV1uTTi+oRqxgST6XS3sqFwf/dPLu1M4zf7Pd7fZDhYbneDo/yzNZvRrxKBsdMmytbWjBGd/YKKUcm6MEAc5fjr7QkMep+FAcbQiVEq8LwgNRDOU8LtsoGVBwHAxTJIcytop6xzkVMLV9Ls7OLftkN0plXbN/cINcxeM9AZFk+hDzikuTXOJCB5pLP/9HsIU3jMbaPoREXEL5e7Vpddvj34sdBCvGUXUxbqoTZ81h2dq18MBGWk//X9+sjcBD8SNzMl/kzU2wqsZP4EXhUnNq5Ty5UiuXt5Xb2yVBSbW7wVvDN/FpxYXz98zMrp1Xo+UystkYG7R9jPLJHgKuCrWvWry4fVWoioA9ZCv6Cp2whxy4wx4i8uRz23MmctrnyoEc6uhdu2BB39o23KfgP/9Lw0bM9kYbbrM3WkR6nmSXNYCByzWke+Gjn6Dr6WzyvBreZwBDHbPWLFAUNFaqbSUwUlMiVuUF0KzFWTZPYw1qga2nWprVlq/pr53PUJVHaWPs9hBwcq8dGuONraV3MEZ4z88/5z0/NMo7B8olxHx8zoxWlZT105mYCJgu9lCe8M3ismxFvCaTKetPy+zIbuL3VSw7P6nsfD59l+KnPf79fxPbPjto1wZK27QnGW3F5RiiVpnc/JctSoWcXwgrZDHgVcKFfKUcdHyMcikfa0VKu78xaEJVFrUey8lrn9UOhoLqtTnhpLikcM77dv7w3zx0k/f3k6u8C6B1G9SWwbPMpHcwfk5e7MQyzmt3gt6P0S8ojb7R07p3Xv0N1b2dEfYOo8DGHVo0xPv18uAn7kxGEUjIw18yWX85Ih5LORIOUd0n6JQX00sS+XOFnQCdFNTSwChgQm19sRPkK7XyjK5av8I/5UZhB6CNjFqjt6Fs9JXvukPLkc6xohOT/M5o4h5yLwLv7T5KpFWu9ojbtHarNuIx7ywQQkQXsj/kCzCUajsszIx/MqvLTH1yP+7DMvoLG57EwOs5ybbTryz2F2N4BRdTUm+Bnl7Fw7KyL5tNKYDD6KAvuM7bmJ6Uvk507Tfeb4f2uoCL5kjRKSiIGSJXHn1EOfIITSiARobxR9HNjzC479G6R3wH2dTwSlTTKyaAj1OG/9PsfkLe9UQ58u+tSM2Bt8h73wLvktHY9fc7yp28XtWR+79WnbtAAX6RazfBW7Oe9Xoe+En5NAZ7Knu33/xOP2lm9LSpXwNf/+eO2oBDKTL8FzGhteKMLO3PWG55xE8wplIKy4UqJXY966hB8jU8Cf5GciwaqKC/Wlv/YiozMkqH6TtOm0m0oG/F3ODcdtVBGsl8aid9uDRDmQEa+kfmz7hw5uyM8/NHBuFa75Lp3nnsJbULrCA0cBRppfoRf2orQjwPZ5CpVBtiw8G9OsrSbYFQaVf3xSv9sy7NYqoyMkrPCou0KnnAs2Kub459baB0+2xviW0/94VJDG7r+LhkQCLjy3Qc4OJe917nnkoBb/RHcHJLzjmbZWo0xmnWnPtGhmlNxtsxCKA2T1342aWjLI3oXPheBP5PKWmzFiziKi9zIuBZbdThef4soupEA8RGd+QGt3FABDa1RbaL1pGZTQJMaGbPFQdLNjNPnQF7bSvmBufYVnq9YpwTnMtUBqGBvwK1LT6f0AIj/PCwXK5CuEg/vHwYfLJjCWMOXfIw1UojtuYbCO65sf6p3Ss5fYLD2WSnJAwJVNf5i4b4fM8sDTChCn3SyNfll0MBBLd7DDqlQaqmmmLF6uINEC04y9/i6BAmbHnTydYSTgyT6mRaqjEW15RshArrZjcD/dJlkmXfI9kI2NR/VPqS+69BGB78K6ZLj0p2WhKncvTWQgxDEMjplp2A/KJfMTqbMjZbmtBAS1W/EJ4d3dmvBmcUMhuhnJ7mc1FyF4BQMy4g3xVgn9e/49T0l5IHS7F37CA++4/9mgcNlEcNKv3Os8GkP4SHzBuQx8LD5uteDXqish2JTuvIzr67wIs89EaOnkq7e8G37BYCUu5Kf/uyQlovSlHiRlxrVGdh+7Oq9VlcvjFXlY2zDdUz/np7YjlIWm6o0aJxEkIhl+n5ngdX8QRFUjnLkOHPV5QX63SMu5RPZq2eW8YuMFy25SIMVWJw5+/jEzV8zOQyYomY/RN3342A5ZvqBOqf7L938jo31d9k3CaDb5ZK0kosR7QlYo4x15lH8OF86ylbAVKOJRIj59EE8ToRdheeqLc6iNwd4Np9UeasTsCCxPYSFMsNojWsVfi0gDueOO41q9yspgnuPodQUWHM68sjeHCBdZeNxiecTn2y3ukkzMLdAZdyl9o2CG/fFWQuAUwIdefdyseZesKNxUevxxxyy7RgOIxKi3wr10fzcKbUM2vEtyppi2qC1YoMZcBgtaJRmaFg9m+p1ddglcmVVgzHrQLInwES7tSwVumn+d3xxHafWeVmN95TNIx3aj+w2F4ixnKDHw63sEuSmnCtEPzfAN6F2NrciEx1ee6NTysabpYSnNI9r31eQuOtvtL1x8M1LOQMDBUVKhlX36L0RNVJ5/JM3ljbH72r1O4WisAjs8IGNj78wXqmjZNcadKDic5lhhCCNqdva+jK2SuqszMrKy10HpbmgbtglHLqD5Ycb5gyBW+Qs34/TclhJ+rtQ8wKZUm5KWWmo06VMJVpNbGlyzxDjP/ZW9n/MypgBcE3wQqwP7kqswpU7UU+QAAzirYzLT51F422KzU+bSegTq1rfIkLEt6kiqmg4HHyP1/Jvkr+B3oTec/+fPmwN6LJqE2RVCsxjFD9Yd2IenQZ7GB7g4OTr7Hq8pfOzLpPO3mv9BSt4NTZnQRvCqtpS4VdBv9+yQWjW9xGm4E5UEiAMF6Q7D+CYyhZbjAXeNgfVi6KZj+f9JwNwr9LrwmysuDDHEvuye/SZ4reTWIY6XoDy6A30hlJ74pmpn93MteS82HBNfbNQGboxsct6Ooc5pMSSskTZs5qtOXjG6HMwE02KPqdZ/L01unQSk+pXZluWwSjAdxeKp9qL1C3pSlYLIm3qQsKEPkAyOdlYZSBhssmvautKkWOMZGToW1DO6ACu9qsXuT3uwSSVy7iLwIH4bUrBp+qv3+m+lTw6VPV90/VKwf3rhwGBz5Yz92Rvf2ttL3sA8GsfgHHZqPvpoKfWHc95DueO8/6FPJHgm0TheGbe7/LKuJUQ9ircVZNSPSoCRJlbz3hPXlL+K4CpDN47/DeHmkUYE8Vn/27qu/NSPVKgN0mAMtfLzywUB3kNrnystSB/FxyRawu3hhb6JzsryOH2WGcHBLmj101MJekPMU1JQvjCr2TGxsiw+yt82Q6iRK6GKejmBS+TZhBoqYuzMUpZhyMfYkGD9dTI2JEBeDlVPIyE2qCug9wRb+Bj5zwZt8/9aeENZa7GkZ7/Oiv4q3YoZ8gAXXbe5KWXoLkPwayngC4b+QGAB6nf3Mk14guWkwAAQUg+M+3UveKXpLRs+kHJ6fXQqPTLkjNxMSo02RBfexkualau3CEmejCTNVCOCW/MgwZNApZrpyLs90MLbJyDUno2yRQwPxdMbEUS8Mlo2KAKmOipyVTjcbggOYnP3nueSQy7idOb+n1ozqdOtWpkx5l2JIJCcnIODiIjQMIOGYVpUWElfgZ9OwiZ6UZgAwkh+grG6BSZoBlxrrONm6Ao+bmtbu6vEFliqlm6tKqWYseNHxcPCIN6WFMhpBc1+A4uUmpw3emaUm693BNMdPE9ZmjEUc/1aJDkxkWMpliMsLT02iyaspCvTqEZGQ+DliVcBbyiM7jsxmnqUs3h8qltLWtuhqyj97NBkyTEwAAAA==", "400": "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", "500": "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"}
MONTHS = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic']
MONO = "AgMono, 'IBM Plex Mono', ui-monospace, Menlo, Consolas, monospace"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'signal.svg')


def fetch(user, token):
    query = ('query($login:String!){user(login:$login){contributionsCollection{contributionCalendar'
             '{weeks{contributionDays{date contributionCount}}}}}}')
    req = urllib.request.Request(
        'https://api.github.com/graphql',
        data=json.dumps({'query': query, 'variables': {'login': user}}).encode(),
        headers={'Authorization': f'bearer {token}', 'Content-Type': 'application/json',
                 'User-Agent': 'signal-svg'})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if data.get('errors'):
        sys.exit(f'GraphQL error: {data["errors"]}')
    weeks = data['data']['user']['contributionsCollection']['contributionCalendar']['weeks']
    return sorted((d['date'], d['contributionCount']) for w in weeks for d in w['contributionDays'])


def t(x, y, s, size, fill, weight=400, anchor='start', ls=0):
    s = s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    a = f' text-anchor="{anchor}"' if anchor != 'start' else ''
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{MONO}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" letter-spacing="{ls}"{a} xml:space="preserve">{s}</text>')


def render(days):
    W, H = 1200, 300
    X0, X1, BASE, AMP = 60, 1140, 226, 128
    counts = [c for _, c in days]
    n = len(counts)
    peak = max(counts) or 1
    total = sum(counts)
    active = sum(1 for c in counts if c)
    step = (X1 - X0) / max(n - 1, 1)

    def y_of(c):
        return BASE - math.sqrt(c / peak) * AMP

    pts = [(X0 + i * step, y_of(c)) for i, c in enumerate(counts)]
    poly = ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts)
    length = sum(math.dist(pts[i], pts[i + 1]) for i in range(n - 1)) + 10
    area = f'M{X0},{BASE} L' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts) + f' L{X1},{BASE} Z'

    b = [f'<rect width="{W}" height="{H}" fill="#070707"/>']
    # grid
    g = []
    for k in range(1, 4):
        y = BASE - AMP * k / 4
        g.append(f'<line x1="{X0}" y1="{y:.1f}" x2="{X1}" y2="{y:.1f}"/>')
    labels = []
    for i, (date, _) in enumerate(days):
        d = datetime.date.fromisoformat(date)
        if d.day == 1:
            x = X0 + i * step
            g.append(f'<line x1="{x:.1f}" y1="{BASE - AMP - 6}" x2="{x:.1f}" y2="{BASE + 6}"/>')
            labels.append(t(x + 5, BASE + 26, MONTHS[d.month - 1], 12.5, '#4d4d4d', ls=1.5))
    b.append('<g stroke="#141414" stroke-width="1">' + ''.join(g) + '</g>')
    b.append(f'<line x1="{X0}" y1="{BASE}" x2="{X1}" y2="{BASE}" stroke="#262626"/>')
    b.extend(labels)

    # trace
    b.append(f'<path d="{area}" fill="url(#area)" opacity="0">'
             f'<animate attributeName="opacity" from="0" to="1" begin="1.6s" dur="1.2s" fill="freeze"/></path>')
    dash = (f'stroke-dasharray="{length:.0f}" stroke-dashoffset="{length:.0f}"')
    draw = (f'<animate attributeName="stroke-dashoffset" from="{length:.0f}" to="0" dur="2.6s" '
            f'begin="0.3s" fill="freeze"/>')
    b.append(f'<polyline points="{poly}" fill="none" stroke="#e5383b" stroke-width="3" opacity="0.45" '
             f'filter="url(#glow)" stroke-linejoin="round" {dash}>{draw}</polyline>')
    b.append(f'<polyline points="{poly}" fill="none" stroke="#ff5a5f" stroke-width="1.4" '
             f'stroke-linejoin="round" {dash}>{draw}</polyline>')

    # peak marker (most recent maximum)
    pi = max(i for i, c in enumerate(counts) if c == peak) if total else n - 1
    px, py = pts[pi]
    b.append(f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="2.9s" dur="0.4s" fill="freeze"/>'
             f'<line x1="{px:.1f}" y1="{py - 6:.1f}" x2="{px:.1f}" y2="{py - 16:.1f}" stroke="#ece8e1"/>'
             + t(px, py - 22, f'{peak}', 12.5, '#ece8e1', anchor='middle') + '</g>')

    # today: pulsing endpoint
    ex, ey = pts[-1]
    b.append(f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="2.9s" dur="0.3s" fill="freeze"/>'
             f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="3.5" fill="#ece8e1"/>'
             f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="3.5" fill="none" stroke="#ece8e1">'
             f'<animate attributeName="r" values="3.5;12" dur="1.8s" repeatCount="indefinite"/>'
             f'<animate attributeName="opacity" values="0.8;0" dur="1.8s" repeatCount="indefinite"/></circle></g>')

    # sweep
    b.append(f'<g opacity="0"><set attributeName="opacity" to="1" begin="3s"/>'
             f'<rect x="{X0 - 120}" y="{BASE - AMP - 6}" width="120" height="{AMP + 12}" fill="url(#trail)">'
             f'<animate attributeName="x" values="{X0 - 120};{X1 - 120}" dur="6s" begin="3s" repeatCount="indefinite"/></rect>'
             f'<rect x="{X0}" y="{BASE - AMP - 6}" width="1.5" height="{AMP + 12}" fill="#ece8e1" opacity="0.5">'
             f'<animate attributeName="x" values="{X0};{X1}" dur="6s" begin="3s" repeatCount="indefinite"/></rect></g>')

    # header + footer text
    b.append(t(X0, 46, 'CH.01', 14, '#e5383b', weight=500, ls=4))
    b.append(t(X0 + 82, 46, 'contributions  //  last 365 days', 14, '#6a6a6a', ls=1.5))
    stats = [('TOTAL', total), ('PEAK', peak), ('ACTIVE DAYS', active)]
    x = X1
    parts = []
    for label, val in reversed(stats):
        v = str(val)
        parts.append(t(x, 46, v, 17, '#ece8e1', weight=300, anchor='end'))
        x -= len(v) * 17 * 0.6 + 10
        parts.append(t(x, 46, label, 12, '#5a5a5a', anchor='end', ls=3))
        x -= len(label) * (12 * 0.6 + 3) + 34
    b.extend(parts)
    b.append(f'<line x1="{X0}" y1="62" x2="{X1}" y2="62" stroke="#1a1a1a"/>')
    b.append(t(X0, 284, f'sync  {days[-1][0]}', 12, '#3f3f3f', ls=2))
    b.append(t(X1, 284, 'sqrt scale', 12, '#3f3f3f', anchor='end', ls=2))
    b.append(f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" fill="none" stroke="#1f1f1f"/>')

    font_css = ''.join(
        f"@font-face{{font-family:AgMono;font-weight:{w};src:url(data:font/woff2;base64,{d}) format('woff2');}}"
        for w, d in FONTS.items())
    defs = (
        f'<style>{font_css}</style>'
        '<linearGradient id="area" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#e5383b" stop-opacity="0.35"/>'
        '<stop offset="1" stop-color="#5c0a14" stop-opacity="0.05"/></linearGradient>'
        '<linearGradient id="trail" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0" stop-color="#e5383b" stop-opacity="0"/>'
        '<stop offset="1" stop-color="#e5383b" stop-opacity="0.12"/></linearGradient>'
        '<filter id="glow" x="-5%" y="-30%" width="110%" height="160%"><feGaussianBlur stdDeviation="3"/></filter>'
        '<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse">'
        '<rect width="4" height="1.3" fill="#000" opacity="0.35"/></pattern>'
        '<filter id="noise" x="0" y="0" width="100%" height="100%">'
        '<feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed="4" stitchTiles="stitch">'
        '<animate attributeName="seed" values="4;11;19;27;35;46" dur="0.7s" calcMode="discrete" repeatCount="indefinite"/>'
        '</feTurbulence><feColorMatrix type="saturate" values="0"/></filter>'
        '<radialGradient id="vig" cx="50%" cy="50%" r="75%"><stop offset="0.55" stop-color="#000" stop-opacity="0"/>'
        '<stop offset="1" stop-color="#000" stop-opacity="0.7"/></radialGradient>')
    overlay = (f'<rect width="{W}" height="{H}" filter="url(#noise)" opacity="0.06"/>'
               f'<rect width="{W}" height="{H}" fill="url(#scan)"/>'
               f'<rect width="{W}" height="{H}" fill="url(#vig)"/>')
    label = f'contribuciones del último año: {total} en total, pico de {peak} en un día, {active} días activos'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
            f'role="img" aria-label="{label}"><title>{label}</title><defs>{defs}</defs>'
            + ''.join(b) + overlay + '</svg>\n')


def main():
    if '--from-json' in sys.argv:
        days = [tuple(d) for d in json.load(open(sys.argv[sys.argv.index('--from-json') + 1]))]
    else:
        token = os.environ.get('GITHUB_TOKEN')
        user = os.environ.get('GH_USER')
        if not token or not user:
            sys.exit('GITHUB_TOKEN and GH_USER are required')
        days = fetch(user, token)
    out = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else OUT
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w', encoding='utf-8') as f:
        f.write(render(days))
    print(f'wrote {out}: {len(days)} days, {sum(c for _, c in days)} contributions')


if __name__ == '__main__':
    main()
