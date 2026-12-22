# Uso: python3 scripts/atualiza_volac.py <toon VOL acumulada> 
# Consulta: ComparaFundos Explode(rumos) com VOL(d,J,,0,4) para J em mes_atual, ano_atual, 12mf, 24mf, 36mf, 60mf
import re, sys, openpyxl
norm=lambda s: re.sub(r'[.,\s]','',s).lower()
COLS=['__volac_mes','__volac_ano','__volac_12_meses','__volac_24_meses','__volac_36_meses','__volac_60_meses']
SEM={'ibgeipca+557%aa','rumosbd','ibgeipca','bdmetaatuarial','ibge_ipca+557%aa','ibge_ipca','bd_metaatuarial'}  # índices sem retorno diário: vol vale
new={}
for l in open(sys.argv[1],encoding='utf8'):
    m=re.match(r'^   - \[\d+\]: (.*)$',l)
    if m:
        p=m.group(1).split(','); vals=p[-6:]; nome=','.join(p[:-6])
        new[norm(nome)]=vals
f='bases/Para_Retorno.xlsx'
wb=openpyxl.load_workbook(f); ws=wb.active
H=[c.value for c in ws[1]]
for c in COLS:
    if c not in H: H.append(c); ws.cell(1,len(H),c)
miss=[]
for r in range(2,ws.max_row+1):
    rec=dict(zip(H,[ws.cell(r,i+1).value for i in range(len(H))]))
    k=norm(rec['cnpj']); v=new.get(k)
    stale=str(rec.get('__ret_mes'))=='[]' and k not in SEM   # série sem dado na data D (regra: mesma data)
    for i,c in enumerate(COLS):
        x='[]' if (v is None or stale or v[i]=='') else v[i].replace('.',',')
        ws.cell(r,H.index(c)+1,x)
    if v is None: miss.append(rec['cnpj'])
print('sem correspondência:',miss)
wb.save(f)
