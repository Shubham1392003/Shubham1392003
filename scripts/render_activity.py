"""Local stats and contribution snake. All activity views use the same GitHub calendar."""
from datetime import date
from common import CYAN,GREEN,FG,MUTED,PURPLE,ORANGE,PALETTE,esc,window,write_svg
from config import USERNAME
from render_info_card import LANG_COLORS

def label(x,y,size,color,value,anchor="middle"):
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" text-anchor="{anchor}">{esc(value)}</text>'

def pending():
    for name,title,width,description in (
        ("github-stats","github.sh",425,"Public repositories, stars and followers"),
        ("github-streak","streak.sh",425,"Active days and contribution streaks"),
        ("languages","languages.sh",460,"Languages in public repositories"),
        ("contrib-skyline","skyline.sh",860,"A year of contributions in 3D"),
        ("contrib-heatmap","contributions.sh",860,"Daily activity and peak contributions"),
        ("contrib-snake","snake.sh",860,"Contribution snake")):
        body = label(width/2,70,14,CYAN,description) + label(width/2,98,11,MUTED,"Waiting for the first GitHub Actions run")
        write_svg(name+".svg",window(width,125,title,body))

def tiles(name,title,items):
    parts=[]
    for i,(key,value,color) in enumerate(items):
        x=72+140*i
        parts.append(label(x,99,27,color,f'{value:,}'))
        parts.append(label(x,127,12,FG,key))
    write_svg(name+'.svg',window(425,165,title,''.join(parts)))

def live(data,prof):
    st = data['stats']
    tiles("github-stats", USERNAME+" / GitHub", [
        ("Public repos",prof['public_repos'],CYAN),("Stars",prof['stars'],GREEN),("Followers",prof['followers'],PURPLE)])
    tiles("github-streak", "Last 12 months", [
        ("Active days",st['active_days'],CYAN),("Streak (days)",st['current_streak'],ORANGE),("Best (days)",st['longest_streak'],PURPLE)])
    langs=prof['languages']
    total=sum(langs.values()) or 1
    parts=[]
    for i,(lang,size) in enumerate(list(langs.items())[:6]):
        y=62+i*25
        c=LANG_COLORS.get(lang,[CYAN,ORANGE,PURPLE,GREEN][i%4])
        parts += [label(20,y,12,FG,lang[:19],"start"),label(440,y,12,MUTED,f'{100*size/total:.1f}%',"end"),
          f'<rect x="174" y="{y-9}" width="200" height="8" rx="3" fill="#21262d"/>',
          f'<rect x="174" y="{y-9}" width="{200*size/total:.2f}" height="8" rx="3" fill="{c}"/>']
    if not langs:
        parts.append(label(230,65,12,MUTED,'No language data available'))
    write_svg('languages.svg',window(460,65+25*max(1,len(parts)//4),'Top languages by code size',''.join(parts)))
    snake(data['days'])

def snake(days):
    dates=[date.fromisoformat(d['date']) for d in days]
    start=dates[0].toordinal()-(dates[0].weekday()+1)%7
    grid={divmod(dt.toordinal()-start,7):d['level'] for dt,d in zip(dates,days)}
    cols=max(x for x,y in grid)+1
    route=[(x,y) for y in range(7) for x in (range(cols) if y%2==0 else reversed(range(cols)))]
    route += [(cols,6),(cols,7),(-1,7),(-1,0),(0,0)]
    step=810/cols
    def xy(x,y):
        return (25+(x+.5)*step,55+y*15)
    pts=[xy(*p) for p in route]
    # A constant travel speed keeps the snake aligned with each disappearing square.
    path='M'+' L'.join(f'{x:.2f},{y:.2f}' for x,y in pts)
    distances=[0]
    for a,b in zip(pts,pts[1:]):
        distances.append(distances[-1]+abs(a[0]-b[0])+abs(a[1]-b[1]))
    out=[]
    for i,pos in enumerate(route[:cols*7]):
        if pos not in grid:
            continue
        lvl=grid[pos]
        x,y=pts[i]
        change=''
        if lvl and i:
            change=f'<animate attributeName="fill" values="{PALETTE[lvl]};{PALETTE[0]};{PALETTE[0]}" keyTimes="0;{distances[i]/distances[-1]:.6f};1" calcMode="discrete" dur="32s" repeatCount="indefinite"/>'
        out.append(f'<rect x="{x-5.8:.2f}" y="{y-5.8:.2f}" width="11.6" height="11.6" rx="2" fill="{PALETTE[lvl] if i else PALETTE[0]}">{change}</rect>')
    for i in reversed(range(7)):
        size=13-i*.8
        out.append(f'<rect x="{-size/2}" y="{-size/2}" width="{size}" height="{size}" rx="3" opacity="{1-.085*i:.2f}" fill="{CYAN}"><animateMotion path="{path}" dur="32s" begin="{-32+i*step*32/distances[-1]:.4f}s" repeatCount="indefinite"/></rect>')
    write_svg('contrib-snake.svg',window(860,184,'snake.sh',''.join(out)))
