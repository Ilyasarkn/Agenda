import os,csv,re,datetime as dt
HERE=os.path.dirname(os.path.abspath(__file__))
# Bron: tools/dagplanning.csv (1 rij per dag). Elke dag wordt 1 hele-dag-event.
rows=list(csv.DictReader(open(os.path.join(HERE,'dagplanning.csv'),encoding='utf-8')))
def esc(s): return s.replace('\\','\\\\').replace(';',r'\;').replace(',',r'\,').replace('\n',r'\n')
stamp=dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
ev=[]
def add(uid,summary,desc,start=None,end=None,s=None,e=None):
    L=['BEGIN:VEVENT',f'UID:{uid}@studieplanning-ilyas',f'DTSTAMP:{stamp}']
    if s is None: L+=[f'DTSTART;VALUE=DATE:{start:%Y%m%d}',f'DTEND;VALUE=DATE:{end:%Y%m%d}','TRANSP:TRANSPARENT']
    else: L+=[f'DTSTART;TZID=Europe/Brussels:{s:%Y%m%dT%H%M%S}',f'DTEND;TZID=Europe/Brussels:{e:%Y%m%dT%H%M%S}']
    L+=[f'SUMMARY:{esc(summary)}',f'DESCRIPTION:{esc(desc)}','END:VEVENT']; ev.append(L)
BLOK=(dt.date(2026,12,19),dt.date(2027,1,6))
for r in rows:
    d=dt.date.fromisoformat(r['datum'])
    parts=['STUDEREN\n'+'\n'.join('- '+t for t in r['taken'].split('|'))]
    parts.append('ANKI NIEUW\n'+r['anki'])
    if r.get('onderhoud'): parts.append('HERHALINGSMOMENT\n'+r['onderhoud'])
    if r['vast']: parts.append('VAST VANDAAG\n'+r['vast'])
    parts.append('Start: 10 min uit het hoofd opschrijven wat je gisteren leerde, dan pas je Anki-herhalingen (nooit overslaan).\nMethode: eerst de samenvatting leren, dan de Anki van dat hoofdstuk als test.')
    add(f'dag-{d}',r['titel'],'\n\n'.join(parts),d,d+dt.timedelta(1))
    o=r.get('onderhoud') or ''
    m=re.match(r'(\d+) min herhaling (.+?): ',o)
    if m: add(f'herh-{d}',f"Herhaling {m.group(2)} ({m.group(1)} min)",o,d,d+dt.timedelta(1))
# KURT-bibreservaties (tools/bibmomenten.csv)
bp=os.path.join(HERE,'bibmomenten.csv')
if os.path.exists(bp):
    for b in csv.DictReader(open(bp,encoding='utf-8')):
        d=dt.date.fromisoformat(b['datum']); h1,m1=map(int,b['start'].split(':')); h2,m2=map(int,b['eind'].split(':'))
        add(f"bib-{b['datum']}-{b['start'].replace(':','')}",f"{b['bib']} – {b['plek']}",f"KURT-reservatie. Vergeet niet in te checken (3 no-shows = 1 week ban).\n{b['adres']}",s=dt.datetime(d.year,d.month,d.day,h1,m1),e=dt.datetime(d.year,d.month,d.day,h2,m2))
tz="""BEGIN:VTIMEZONE
TZID:Europe/Brussels
BEGIN:STANDARD
DTSTART:19701025T030000
RRULE:FREQ=YEARLY;BYMONTH=10;BYDAY=-1SU
TZOFFSETFROM:+0200
TZOFFSETTO:+0100
TZNAME:CET
END:STANDARD
BEGIN:DAYLIGHT
DTSTART:19700329T020000
RRULE:FREQ=YEARLY;BYMONTH=3;BYDAY=-1SU
TZOFFSETFROM:+0100
TZOFFSETTO:+0200
TZNAME:CEST
END:DAYLIGHT
END:VTIMEZONE"""
def fold(line):
    b=line.encode(); out=[]
    while len(b)>75:
        c=75
        while (b[c]&0xC0)==0x80: c-=1
        out.append(b[:c].decode()); b=b' '+b[c:]
    out.append(b.decode()); return '\r\n'.join(out)
L=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Claude//Studieplanning Ilyas//NL','CALSCALE:GREGORIAN','X-WR-CALNAME:Studieplanning sem 1','X-WR-TIMEZONE:Europe/Brussels','REFRESH-INTERVAL;VALUE=DURATION:PT1H','X-PUBLISHED-TTL:PT1H']+tz.split('\n')
for e in ev: L+=e
L.append('END:VCALENDAR')
open(os.path.join(HERE,'..','studieplanning.ics'),'w',newline='').write('\r\n'.join(fold(l) for l in L)+'\r\n')
print(len(ev))
