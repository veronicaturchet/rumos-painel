import re, sys, openpyxl, datetime, shutil
HOJE=datetime.date.today().strftime('%d/%m/%Y')
TOON, DATA = sys.argv[1], sys.argv[2]   # arquivo toon, dd/mm/yyyy
SO_MENSAL='--so-mensal' in sys.argv   # fechamento do mês anterior: só atualiza Para_Retorno Mensal
d=datetime.datetime.strptime(DATA,"%d/%m/%Y")
norm=lambda s: re.sub(r'[.,\s]','',s).lower()
hdr=None; new={}
for l in open(TOON,encoding='utf8'):
    if l.startswith('  linha['): hdr=l.split('{')[1].split('}')[0].split(',')
    m=re.match(r'^   - \[\d+\]: (.*)$',l)
    if m:
        p=m.group(1).split(','); n=len(hdr)
        p=[','.join(p[:len(p)-n+1])]+p[len(p)-n+1:]
        new[norm(p[0])]=dict(zip(hdr,p))
def fmt(v): 
    if v in ('',None): return '[]'
    return str(v).replace('.',',')
SEM={'ibgeipca+557%aa','rumosbd','ibgeipca','bdmetaatuarial','ibge_ipca+557%aa','ibge_ipca','bd_metaatuarial'}
wb=openpyxl.load_workbook('bases/Para_Retorno.xlsx'); ws=wb.active
H=[c.value for c in ws[1]]; old={}
for r in range(2,ws.max_row+1):
    row=[c.value for c in ws[r]]; rec=dict(zip(H,row)); old[r]=rec
miss=[]
for r,rec in old.items():
    k=norm(rec['cnpj']); n=new.get(k)
    if n is None: miss.append(rec['cnpj']); continue
    for c in H:
        if c.startswith('__ret_') or c.startswith('__vol_'):
            sem_dado = n.get('__ret_mes','')=='' and k not in SEM   # série sem dado na data D (regra: mesma data) -> retorno e vol vazios
            v='[]' if (k in SEM and c.startswith('__ret_')) or sem_dado else fmt(n.get(c))
            ws.cell(r,H.index(c)+1,v)
    ws.cell(r,H.index('__data_analise')+1,DATA)
print('sem correspondência:',miss)
if not SO_MENSAL:
    shutil.copy('bases/Para_Retorno.xlsx','/tmp/Para_Retorno_prev.xlsx')
    wb.save('bases/Para_Retorno.xlsx')
# --- Mensal: substitui (ou cria) as linhas do mês de DATA (retorno acumulado do mês até a data)
wm=openpyxl.load_workbook('bases/Para_Retorno Mensal.xlsx')
s1=wm['Sheet1']; rows=[[c.value for c in r] for r in s1.iter_rows(min_row=2)]
ym=(d.year,d.month)
mes=[r for r in rows if (r[0].year,r[0].month)==ym]
if mes: base=mes
else:
    ult=max((r[0].year,r[0].month) for r in rows); base=[r for r in rows if (r[0].year,r[0].month)==ult]
key=lambda rec: rec['__cnpj'] if rec['__cnpj'] not in (None,'[]') else rec['cnpj']
vals={}
for r0 in base:
    c=r0[1]; nk=None
    for x in [c]+[rec['cnpj'] for rec in old.values() if norm(key(rec))==norm(c)]:
        if norm(x) in new: nk=norm(x);break
    vals[c]=None if nk is None or nk in SEM or new[nk]['__ret_mes']=='' else float(new[nk]['__ret_mes'])/100
print('Mês sem valor:',[c for c,v in vals.items() if v is None])
s1.delete_rows(2,s1.max_row)
for r in rows:
    if (r[0].year,r[0].month)==ym: continue
    s1.append(r)
for r in base:
    if vals[r[1]] is None: continue
    s1.append([d,r[1],r[2],r[3],vals[r[1]]])
t=wm['Tabela']; codes_t=[c.value for c in t[2]][1:]
last=t.max_row
if (t.cell(last,1).value.year,t.cell(last,1).value.month)!=ym:
    last+=1
t.cell(last,1,d)
for i,c in enumerate(codes_t):
    t.cell(last,i+2,vals.get(c))
n=wm['Notas']
for row in n.iter_rows(min_row=2):
    if row[0].value=='Fonte': row[1].value=f"Comdinheiro, ComparaFundos (retorno do mês, Explode(rumos)), consulta em {HOJE}; histórico mensal desde dez/2014 até {DATA}."
    if row[0].value=='Defasagens':
        row[1].value=(row[1].value or '').split(' Atualização de ')[0]+f" Atualização de {HOJE}: o mês corrente é parcial (retorno acumulado do mês até {DATA}); a linha tem a data {DATA} e é substituída a cada atualização até o fechamento do mês. Séries sem dado na data de análise ficam sem valor."
wm.save('bases/Para_Retorno Mensal.xlsx')
