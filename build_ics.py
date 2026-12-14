"""Writes cal/<event id>.ics for every event in events.json. Run after any change to events.json."""
import json, datetime, os, glob
d = json.load(open('events.json', encoding='utf-8'))
os.makedirs('cal', exist_ok=True)
for f in glob.glob('cal/*.ics'):
    os.remove(f)
def esc(s): return s.replace('\\', '\\\\').replace(';', '\\;').replace(',', '\\,').replace('\n', '\\n')
def fold(line):
    b, out = line.encode(), []
    while len(b) > 73:
        cut = 73
        while (b[cut] & 0xC0) == 0x80: cut -= 1
        out.append(b[:cut].decode()); b = b[cut:]
    out.append(b.decode()); return '\r\n '.join(out)
stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
for e in d['events']:
    tbc = e.get('dateStatus') == 'To verify'
    end = (datetime.date.fromisoformat(e['end']) + datetime.timedelta(days=1)).strftime('%Y%m%d')
    venue = e.get('venue') or ''
    loc = (venue + ', ' if venue and 'not yet' not in venue.lower() else '') + e.get('city', '')
    desc = '\n'.join(x for x in [e.get('hook', ''), 'Expected date, not yet confirmed by the organiser.' if tbc else '',
                                  'Event site: ' + e.get('url', ''), 'Planner: ' + d.get('pageUrl', '') + '#' + e['id']] if x)
    lines = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Across Assist//Industry Events//EN', 'CALSCALE:GREGORIAN', 'METHOD:PUBLISH',
             'BEGIN:VEVENT', 'UID:' + e['id'] + '@acrossassist-events', 'DTSTAMP:' + stamp,
             'DTSTART;VALUE=DATE:' + e['start'].replace('-', ''), 'DTEND;VALUE=DATE:' + end,
             'SUMMARY:' + esc(e['name'] + (' (date to confirm)' if tbc else '')), 'LOCATION:' + esc(loc),
             'DESCRIPTION:' + esc(desc), 'URL:' + e.get('url', ''), 'TRANSP:TRANSPARENT', 'END:VEVENT', 'END:VCALENDAR']
    with open('cal/' + e['id'] + '.ics', 'w', newline='', encoding='utf-8') as fh:
        fh.write('\r\n'.join(fold(x) for x in lines) + '\r\n')
print('wrote', len(d['events']), 'calendar files')
