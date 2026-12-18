from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs
from html import escape

HOST, PORT = '127.0.0.1', 8000
STATE = {'needs':['Wheelchair user','Difficulty walking'],'preferences':['Avoid stairs','Prefer gentler slopes'],'reports':[{'type':'Broken elevator','place':'Lloyd Center · West entrance','when':'25 min ago'},{'type':'Blocked ramp','place':'Holladay St','when':'1 hr ago'},{'type':'Sidewalk construction','place':'Oak St & 8th Ave','when':'2 hrs ago'}],'requests':[{'name':'Eleanor M.','distance':'0.3 km away','detail':'My wheelchair broke.','time':'Today · 2:30 PM'},{'name':'David R.','distance':'0.6 km away','detail':'Help me find an entrance.','time':'Today · 3:15 PM'}],'points':240,'availability':False,'message':''}
NAV=[('routes','Routes'),('reports','Reports'),('help','Help'),('rewards','Rewards'),('profile','Profile')]
def page(title,body,active='routes'):
    nav=''.join(f'<a class="navitem {"active" if key==active else ""}" href="/{key}"><span>{label[0]}</span>{label}</a>' for key,label in NAV)
    notice=f'<div class="notice">{escape(STATE["message"])}</div>' if STATE['message'] else ''
    return f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{title} · Hit the Road</title><link rel="stylesheet" href="/style.css"></head><body><div class="phone"><header><a class="brand" href="/"><b>↗</b> Hit the Road</a><span class="signal">▮ ▮ ▰</span></header>{notice}{body}<nav>{nav}</nav></div></body></html>'
def shell(body,active='routes'): return page('Hit the Road',body,active)
def card(title,content): return f'<section class="card"><h3>{title}</h3>{content}</section>'
def button(text,href=None,kind='primary'):
    return f'<a class="button {kind}" href="{href}">{text}</a>' if href else f'<button class="button {kind}" type="submit">{text}</button>'
def checkbox_group(name,options,selected):
    return ''.join(f'<label class="choice"><input type="checkbox" name="{name}" value="{escape(o)}" {"checked" if o in selected else ""}><span>{escape(o)}</span></label>' for o in options)
class App(BaseHTTPRequestHandler):
    def send(self,content,status=200,content_type='text/html; charset=utf-8'):
        data=content.encode(); self.send_response(status); self.send_header('Content-Type',content_type); self.send_header('Content-Length',str(len(data))); self.end_headers(); self.wfile.write(data)
    def do_GET(self):
        path=self.path.split('?')[0]
        if path=='/style.css':
            try: self.send(open('style.css','r',encoding='utf-8').read(),content_type='text/css; charset=utf-8')
            except OSError: self.send('/* CSS file not found */',404,'text/css')
            return
        if path in ('/','/home'):
            body='<div class="maphero"><div class="maplabel">YOUR CITY, MADE ACCESSIBLE</div><div class="route-line"></div><span class="pin p1">●</span><span class="pin p2">●</span><span class="maptag">Your destination</span></div><p class="eyebrow">WELCOME</p><h1>Explore your city<br>with confidence.</h1><p class="muted">Find the best route for you and help make streets more accessible.</p><div class="stack">'+button('♡  I Need Help','/routes')+button('♧  I Want to Volunteer','/volunteer','secondary')+'</div><div class="center small"><a href="/signup">Sign up</a>　·　<a href="/signup">Log in</a></div><p class="footnote">⌖ Portland, Oregon · Demo neighborhood</p>'
            self.send(shell(body)); return
        if path=='/routes':
            body='<p class="eyebrow">LLOYD DISTRICT · PORTLAND</p><h1>Accessible routes</h1><p class="muted">Find a route that fits your mobility needs.</p><form method="post" action="/destination" class="form"><label>DESTINATION</label><input name="destination" value="Lloyd Center" required><button class="button primary">Find routes →</button></form><div class="mapbox"><div class="street s1">Oak St</div><div class="street s2">Holladay Park</div><div class="route-line"></div><span class="pin p1">●</span><span class="pin p2">●</span><span class="maptag">You are here</span></div>'+card('No-stairs route','<p class="routeinfo">◷ 12 min · 0.7 km<br>⌖ 2 marked crossings</p><span class="tag">Recommended</span>')+button('Compare 2 routes','/compare')+'<p class="hint">⚠ Barrier alerts from recent community reports.</p>'
            self.send(shell(body)); return
        if path=='/profile':
            needs=['Wheelchair user','Visual impairment','Hearing impairment','Difficulty walking','Older adult','Other health condition']; prefs=['Avoid stairs','Prefer gentler slopes','Use marked crossings']
            body='<p class="eyebrow">YOUR ACCESSIBILITY PROFILE</p><h1>Make routes work for you</h1><p class="muted">Choose all that apply. You can change these later.</p><form method="post" action="/save-profile"><h3>Accessibility needs</h3><div class="choices">'+checkbox_group('needs',needs,STATE['needs'])+'</div><h3>Route preferences</h3><div class="choices">'+checkbox_group('preferences',prefs,STATE['preferences'])+'</div><button class="button primary">Save and view routes →</button></form>'
            self.send(shell(body,'profile')); return
        if path=='/reports':
            body='<p class="eyebrow">COMMUNITY SAFETY</p><h1>Community reports</h1><p class="muted">Check for barriers before you head out.</p><div class="mapbox mini"><span class="alert a1">⚠</span><span class="alert a2">⚠</span><span class="alert a3">⚠</span></div>'+button('+ Report a barrier','/report')+'<h3>Recent reports</h3>'
            for r in STATE['reports']: body+=card('⚠ '+escape(r['type']),f'<p class="muted">{escape(r["place"])} · {escape(r["when"])}</p>')
            self.send(shell(body,'reports')); return
        if path=='/report':
            body='<p class="eyebrow">COMMUNITY REPORT</p><h1>Report a barrier</h1><p class="muted">Submit a sample barrier to help others plan their journey.</p><form method="post" action="/submit-report" class="form"><label>REPORT LOCATION</label><input name="place" value="Holladay St" required><label>BARRIER TYPE</label><select name="kind"><option>Blocked ramp</option><option>Broken elevator</option><option>Sidewalk construction</option><option>Unsafe crossing</option><option>Other</option></select><button class="button primary">Submit sample report</button></form>'+button('Cancel','/reports','secondary')
            self.send(shell(body,'reports')); return
        if path=='/help':
            body='<p class="eyebrow">VOLUNTEER HUB</p><h1>Help nearby</h1><p class="muted">See what neighbors need and choose when to help.</p>'+card('Lloyd District','<p>⌖ Portland, Oregon · Your service area</p><p>Availability: <b>'+('Available' if STATE['availability'] else 'Not set')+'</b></p>')+button('Set my availability','/volunteer','secondary')+'<h3>Nearby requests</h3>'
            for i,r in enumerate(STATE['requests']): body+=card(escape(r['name'])+' <span class="tag">'+escape(r['distance'])+'</span>',f'<p>{escape(r["detail"])}</p><p class="muted">{escape(r["time"])}</p><form method="post" action="/accept"><input type="hidden" name="index" value="{i}"><button class="button primary">Accept help request</button></form>')
            self.send(shell(body,'help')); return
        if path=='/volunteer':
            body='<p class="eyebrow">VOLUNTEER SIGN-UP</p><h1>Set your availability</h1><p class="muted">Try signing up to help in the Lloyd District.</p>'+card('Lloyd District','<p>⌖ Portland, Oregon</p><p>Availability status: '+('Available today' if STATE['availability'] else 'Not available')+'</p>')+'<form method="post" action="/availability"><button class="button primary">'+('Turn availability off' if STATE['availability'] else 'Register as available')+'</button></form>'+button('Cancel','/help','secondary')
            self.send(shell(body,'help')); return
        if path=='/rewards':
            body='<p class="eyebrow">VOLUNTEER PROFILE</p><h1>Your impact</h1><p class="muted">Every small act makes the city more accessible.</p>'+card('LEVEL 2 · NEIGHBORHOOD GUIDE',f'<h2>{STATE["points"]} points</h2><p>6 assists · 8 assists completed</p><div class="progress"><span></span></div><p class="muted">60 points to Level 3</p>')+card('Earned badges','<div class="badges"><span>✓ First Assist</span><span>⌁ Route Ally</span><span>⚡ Quick Help</span></div>')+card('Completed assistance','<p>✓ Escorted a neighbor to the MAX</p><p>✓ Found a no-stairs entrance</p>')
            self.send(shell(body,'rewards')); return
        if path=='/compare':
            body='<p class="eyebrow">ROUTE OPTIONS</p><h1>Compare routes</h1><p class="muted">Both options take you to the accessible entrance at Lloyd Center.</p>'+card('✓ Step-free route','<p>12 min · 0.7 km · Gentle slopes and two marked crossings</p>')+card('⌖ Quicker route','<p>9 min · 0.5 km · One steep block and a flight of stairs</p>')+button('Back to map','/routes')
            self.send(shell(body)); return
        if path=='/signup':
            body='<p class="eyebrow">ACCESSWAY ACCOUNT</p><h1>Sign up or log in</h1><p class="muted">Create an account or log in to your account.</p><form method="post" action="/signup" class="form"><label>NAME</label><input name="name" placeholder="Your name" required><label>EMAIL</label><input name="email" type="email" placeholder="you@example.com" required><button class="button primary">Continue</button></form>'+button('Cancel','/','secondary')
            self.send(shell(body)); return
        self.send('<h1>Page not found</h1>'+button('Home','/'),404)
    def do_POST(self):
        length=int(self.headers.get('Content-Length',0)); data=parse_qs(self.rfile.read(length).decode()); path=self.path
        if path=='/save-profile':
            STATE['needs']=data.get('needs',[]); STATE['preferences']=data.get('preferences',[]); STATE['message']='Your accessibility profile has been saved.'; dest='/routes'
        elif path=='/destination': STATE['message']='Sample routes for '+data.get('destination',['your destination'])[0]+'.'; dest='/compare'
        elif path=='/submit-report':
            STATE['reports'].insert(0,{'type':data.get('kind',['Barrier'])[0],'place':data.get('place',['Unknown location'])[0],'when':'Just now'}); STATE['message']='Your community report has been submitted.'; dest='/reports'
        elif path=='/availability': STATE['availability']=not STATE['availability']; STATE['message']='Your availability has been updated.'; dest='/help'
        elif path=='/accept':
            idx=int(data.get('index',['-1'])[0])
            if 0<=idx<len(STATE['requests']):
                req=STATE['requests'].pop(idx); STATE['points']+=20; STATE['message']='Request accepted: '+req['name']+'. You earned 20 demo points.'
            dest='/help'
        elif path=='/signup': STATE['message']='Demo account form submitted. Account creation is not connected to a real service.'; dest='/profile'
        else: dest='/'
        self.send_response(303); self.send_header('Location',dest); self.end_headers()
if __name__=='__main__':
    print(f'Hit the Road is running at http://{HOST}:{PORT}'); print('Press Ctrl+C to stop the server.'); HTTPServer((HOST,PORT),App).serve_forever()
