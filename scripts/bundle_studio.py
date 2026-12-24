"""Bundle SciFig Studio 3.2 projects into one offline editor."""
import argparse,json,re
from pathlib import Path

def safe_json(value):return json.dumps(value,ensure_ascii=False).replace('<',r'\u003c')
def main():
 ap=argparse.ArgumentParser();ap.add_argument('template',type=Path);ap.add_argument('output',type=Path);ap.add_argument('projects',nargs='+',type=Path);a=ap.parse_args()
 html=a.template.read_text(encoding='utf-8-sig')
 if 'id="collection"' in html:ap.error('Use an original single-chart Studio template')
 for marker in ['<main>','id="project"','let p=','function refresh','function saved','id="portable"']:
  if marker not in html:ap.error('Unsupported Studio template: missing '+marker)
 projects=[json.loads(p.read_text(encoding='utf-8-sig')) for p in a.projects]
 for p in projects:
  if p.get('version')!=1 or not p.get('series') or not p.get('rows') or not isinstance(p.get('synthetic_data'),bool):ap.error('Invalid project')
  if any(len(row)!=len(p['series'])+1 for row in p['rows']):ap.error('Invalid row width')
 html,n=re.subn(r'(<script id="project" type="application/json">).*?(</script>)',lambda m:m[1]+safe_json(projects[0])+m[2],html,count=1,flags=re.S)
 if n!=1:ap.error('Missing project payload')
 bar='<div style="padding:12px 3%;background:#e7f1f4"><b>辰华数据 · 全部图表</b> <select id="chart-select" style="min-width:45%"></select> <button id="save-collection">保存全部图表为一个 HTML</button><span> 切换保留修改；关闭前请保存全部。</span></div>'
 html=html.replace('<main>',bar+'<main>',1)
 html=html.replace('<script id="project"','<script id="collection" type="application/json">'+safe_json(projects)+'</script>\n<script id="project"',1)
 js=Path(__file__).with_name('collection.js').read_text(encoding='utf-8')
 html+='\n<script>'+js+'</script>\n'
 with a.output.open('x',encoding='utf-8') as f:f.write(html)
 print(str(a.output))
if __name__=='__main__':main()
