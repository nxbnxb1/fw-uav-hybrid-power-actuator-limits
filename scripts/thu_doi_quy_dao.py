"""Issue #22, câu 3-4: bay lại các chuyến hỏng với các cách đổi quỹ đạo chưa dùng AI, cùng chuỗi gió.

    python scripts/thu_doi_quy_dao.py bay         bay 246 chuyến, ghi results/issue22/ket_qua.jsonl và log (không đưa log lên git)
    python scripts/thu_doi_quy_dao.py phan_tich   ngân sách ắc quy, dấu hiệu báo trước, so các cách đổi -> results/issue22/bang.md
    python scripts/thu_doi_quy_dao.py cong_thuc   bán kính rẽ và năng lượng leo: công thức so với mô phỏng -> results/issue22/cong_thuc.md
    python scripts/thu_doi_quy_dao.py hinh        hình hai chuyến hỏng -> docs/bao_cao/hinh_2026-12-26_hai_chuyen.png

Mã do AI (Claude) viết."""
import sys,json,os; sys.path.insert(0,os.path.join(os.path.dirname(__file__),'..'))
RA='results/issue22'; os.makedirs(RA+'/log',exist_ok=True)
import numpy as np, scripts.bang_chung_gioi_han as B
from sim import kich_ban
from sim.gio import Gio
from sim.cham_that_bai import cham
from multiprocessing import Pool
VC={0:3.76,30:3.55,45:3.15}; WD=1.5
def goc_ngan(phi,leo): return B.lenh(phi,leo)
def go(a):
    loai,bo,phi,leo,soc,gio,seed,cach=a
    kw={"battery.soc0":soc} if loai=='dai' else {}
    m=B.tao_uav(bo,11.0,dt=B.DT,them=kw)
    c0=B.lenh_dai if loai=='dai' else goc_ngan(phi,leo); T=600. if loai=='dai' else 90.
    st={'ga':0.,'h':B.H0,'t':0.,'sat':0.,'k':-1,'H':180.}
    if loai=='ngan':
        v=min(leo,VC[phi]-WD); T0=90/max(leo,.1); T1=90/max(v,.1)
        t0={'cham':10.,'som':max(10+T0/2-T1/2,0.)}.get(cach,10.)
        def c(t):
            d=dict(c0(t))
            if cach in('cham','som'): d['h']=B.H0+min(max(t-t0,0)*v,90.)
            if cach=='phan_ung':
                dt=t-st['t']
                if dt>0:
                    st['t']=t; st['sat']=st['sat']+dt if st['ga']>=.999 else 0.
                    r=leo if st['sat']<1. else 1.
                    st['h']+=np.clip(d['h']-st['h'],-leo*dt,r*dt); st['log'][round(t/B.DT)]=st['h']
                d['h']=st['log'].get(round(t/B.DT),st['h'])
            return d
        st['log']={0:B.H0}
    else:
        Pfc={'A':800.,'B':500.}[bo]
        def c(t):
            d=dict(c0(t)); n,s=divmod(t,200.)
            if cach=='leo2':
                h=2*min(s,90.) if s<100 else 180-3*min(s-100,60.); d['h']=B.H0+h
            if cach=='V21': d['Va']=21.
            if cach=='tran_H':
                if n not in st:
                    kH=((1106+20)/.95-Pfc)*60/(38*2.3*3600)/180     # SOC mất cho mỗi mét leo ở 3 m/s
                    st[n]=float(np.clip((m.bat.soc-.30-.02)/kH,0,180))
                d['h']=min(d['h'],B.H0+st[n])
            return d
    base=B.EMSDai if loai=='dai' else B.EMSP1
    class Doc(B.DocLQI):
        def __call__(self,x,aux,cmd,dt):
            u,i=super().__call__(x,aux,cmd,dt); st['ga']=u[3]; return u,i
    with B._thay_the(Doc,base):
        L,info=kich_ban.chay(m,lenh=c,Tend=T,Va0=(21. if cach=='V21' else B.V),h0=B.H0,gio=Gio(gio,Tend=T+1,dt=B.DT,seed=seed,V=B.V),wn_th=9.)
    h0=np.array([c0(t)['h'] for t in L['t']]); C=info['C']
    r=cham(L['t'],L['h'],L['h_c'],L['alpha'],C['alpha'],phi=L['phi'],mat_ks=info['t_hong'] is not None)
    n=5
    if cach=='goc':
        np.savez_compressed(f'{RA}/log/{loai}_{bo}_{phi}_{leo}_{soc}_{gio}_{seed}.npz',**{k:np.asarray(L[k][::n],dtype=np.float32) for k in('t','h','h_c','Va','dt_cmd','dt_app','soc','P_mot','v_sc','de','alpha')})
    return dict(loai=loai,bo=bo,phi=phi,leo=leo,soc=soc,gio=gio,seed=seed,cach=cach,hong=r['that_bai'],ly=r['ly_do'],t_hong=r['t_hong'],eh=r['eh'],
                lech_goc=float(np.max(np.abs(L['h']-h0))),lech_lenh=float(np.max(np.abs(L['h_c']-h0))),Vmin=float(L['Va'].min()),H=[round(st[k]) for k in (0.,1.,2.) if k in st])
def bay():
    J=[]
    for i,(phi,leo) in enumerate(B.BAI):
        for g in('mil_vua','mil_manh'):
            try: R=json.load(open(f'results/bang_chung/ngan_{i}_{g}.json'))
            except FileNotFoundError: continue
            for r in R:
                if r['ban']!='đủ giới hạn': continue
                J.append(('ngan','A',phi,leo,0,g,r['seed'],'goc'))
                if r['that_bai']: J+=[('ngan','A',phi,leo,0,g,r['seed'],x) for x in('cham','som','phan_ung')]
    for bo in'AB':
        for s in(33,40,50,80):
            for r in json.load(open(f'results/bang_chung/dai_{bo}_{s}.json')):
                if r['ban']!='đủ giới hạn': continue
                J.append(('dai',bo,0,3.,s/100,r['gio'],r['seed'],'goc'))
                if r['that_bai']: J+=[('dai',bo,0,3.,s/100,r['gio'],r['seed'],x) for x in('leo2','V21','tran_H')]
    open(RA+'/ket_qua.jsonl','a').close(); K=('loai','bo','phi','leo','soc','gio','seed','cach'); D={tuple(json.loads(l)[k] for k in K) for l in open(RA+'/ket_qua.jsonl')}; J=[j for j in J if j not in D]
    print(len(J),flush=True)
    with open(RA+'/ket_qua.jsonl','a') as f, Pool(os.cpu_count()) as p:
        for r in p.imap_unordered(go,J): f.write(json.dumps(r,ensure_ascii=False)+'\n'); f.flush()


def ngan_sach(bo,soc,U=38.,Us=43.,Q=2.3,I_sac=4.6):
    """Lúc ắc quy chạm 30 % [s] theo lịch leo hạ của lenh_dai, không dùng gió; None nếu không chạm.
    Công suất động cơ lấy ở mô phỏng không gió: leo 1106 W, bay bằng 466 W, hạ -29 W."""
    Pfc={'A':800.,'B':500.}[bo]; s=soc
    for t in range(600):
        x=t%200; P=1106 if x<60 else 466 if x<100 else -29 if x<160 else 466
        pb=(P+20)/.95-Pfc; i=pb/U if pb>0 else max(pb*.95/Us,-I_sac)
        s=min(s-i/(Q*3600),.9)
        if s<=.30: return t
    return None

def luc_dau(t,m,giu):
    n=max(int(giu/.05),1); c=np.convolve(m.astype(float),np.ones(n))[:len(m)]; i=int(np.argmax(c>=n-.01))
    return float(t[i]) if c[i]>=n-.01 else None

def phan_tich():
    R=[json.loads(l) for l in open(RA+'/ket_qua.jsonl')]; q=lambda x:str(x).replace('.',',')
    md=['# Issue 22: số liệu cho báo cáo 26/12/2026 (tạo bởi scripts/thu_doi_quy_dao.py phan_tich)','','## Ngân sách ắc quy so với mô phỏng','','| Bộ | Ắc quy đầu | Chuỗi gió | Tính tay chạm 30 % (s) | Mô phỏng chạm 30 % (s) | Lệch quá 20 m (s) |','|---|---|---|---|---|---|']
    M=[0]*4
    for r in sorted([r for r in R if r['loai']=='dai' and r['cach']=='goc'],key=lambda r:(r['bo'],r['soc'],r['seed'])):
        d=np.load(f"{RA}/log/dai_{r['bo']}_0_3.0_{r['soc']}_{r['gio']}_{r['seed']}.npz"); m=d['soc']<=.3003; p=ngan_sach(r['bo'],r['soc'])
        M[(p is None)*2+(not r['hong'])]+=1
        md.append(f"| {r['bo']} | {round(r['soc']*100)} % | {r['seed'] or 'không gió'} | {'—' if p is None else p} | {q(round(float(d['t'][m][0]),1)) if m.any() else '—'} | {q(round(r['t_hong'],1)) if r['hong'] else 'đạt'} |")
    md+=['',f'Báo hỏng và hỏng: {M[0]}; báo hỏng mà đạt: {M[1]}; báo đạt mà hỏng: {M[2]}; báo đạt và đạt: {M[3]}.','','## Dấu hiệu khi đang bay, 100 chuyến 90 s','','| Dấu hiệu | Bắt được | Báo nhầm | Sớm, trung vị (s) | Sớm, ít nhất (s) |','|---|---|---|---|---|']
    S={'Ga 100 % liền 1 s':lambda d:luc_dau(d['t'],d['dt_cmd']>=.999,1),'Ga 100 % liền 3 s':lambda d:luc_dau(d['t'],d['dt_cmd']>=.999,3),'Tốc độ dưới 21 m/s liền 1 s':lambda d:luc_dau(d['t'],d['Va']<21,1),
       'Lệch độ cao quá 8 m':lambda d:luc_dau(d['t'],abs(d['h']-d['h_c'])>8,.05),'Lệch độ cao quá 10 m':lambda d:luc_dau(d['t'],abs(d['h']-d['h_c'])>10,.05)}
    N=[r for r in R if r['loai']=='ngan' and r['cach']=='goc']
    for ten,f in S.items():
        L=[];nh=0
        for r in N:
            a=f(np.load(f"{RA}/log/ngan_A_{r['phi']}_{r['leo']}_0_{r['gio']}_{r['seed']}.npz"))
            if r['hong'] and a is not None and a<r['t_hong']: L.append(r['t_hong']-a)
            if not r['hong'] and a is not None: nh+=1
        md.append(f"| {ten} | {len(L)}/{sum(r['hong'] for r in N)} | {nh}/{sum(not r['hong'] for r in N)} | {q(round(float(np.median(L)),1))} | {q(round(min(L),1))} |")
    md+=['','## Các cách đổi, bay lại đúng chuyến hỏng và chuỗi gió','','| Loại | Cách | Cứu được | Lệch đường gốc, trung vị mọi chuyến (m) | Lệch đường gốc, trung vị chuyến cứu được (m) |','|---|---|---|---|---|']
    for loai,cc in(('ngan',('goc','cham','som','phan_ung')),('dai',('goc','leo2','V21','tran_H'))):
        for c in cc:
            v=[r for r in R if r['loai']==loai and r['cach']==c and (c!='goc' or r['hong'])]; k=[r['lech_goc'] for r in v if not r['hong']]
            md.append(f"| {loai} | {c} | {len(k)}/{len(v)} | {q(round(float(np.median([r['lech_goc'] for r in v])),1))} | {q(round(float(np.median(k)),1)) if k else '—'} |")
    open(RA+'/bang.md','w',encoding='utf-8').write('\n'.join(md)+'\n'); print('\n'.join(md))

def cong_thuc():
    from sim.trim import trim
    q=lambda x,n=1:f'{x:.{n}f}'.replace('.',',')
    md=['# Issue 22: công thức so với mô phỏng (tạo bởi scripts/thu_doi_quy_dao.py cong_thuc)','','## Rẽ đều, bộ A, 25 m/s, không gió','','| Góc nghiêng (°) | Bán kính công thức (m) | Bán kính mô phỏng (m) | Lệch ở góc 90° (m) | Cánh lái độ cao (°) |','|---|---|---|---|---|']
    for phi in(30,40,45):
        tg=np.tan(np.radians(phi)); w=B.G*tg/B.V; m=B.tao_uav('A',11.0,dt=B.DT)
        with B._thay_the(B.DocLQI,B.EMSP1): L,_=kich_ban.chay(m,lenh=lambda t:dict(h=B.H0,Va=B.V,chi=w*max(t-5,0)),Tend=50.,Va0=B.V,h0=B.H0,wn_th=9.)
        k=L['t']>40; x=np.unwrap(L['chi'])[k]; R=float(np.mean(L['Va'][k]))/((x[-1]-x[0])/((k.sum()-1)*B.DT)); R0=B.V**2/B.G/tg
        md.append(f"| {phi} | {q(R0)} | {q(R)} | {q(R0*(2**.5-1))} | {q(np.degrees(np.mean(L['de'][k])))} |")
    P=B.tao_uav('B',11.0).P
    md+=['','## Ắc quy phải bù để lên 180 m, bộ B, 25 m/s, không gió','','| Tốc độ leo (m/s) | Công suất động cơ (W) | Ắc quy bù (W) | Thời gian (s) | Năng lượng (kJ) |','|---|---|---|---|---|']
    for v in(1.,2.,3.):
        a=trim(P,B.V,np.arcsin(v/B.V))['aux']; pm=a['V_in']*a['i_m']; pb=(pm+20)/.95-500
        md.append(f"| {v:.0f} | {pm:.0f} | {pb:.0f} | {180/v:.0f} | {q(pb*180/v/1e3)} |")
    open(RA+'/cong_thuc.md','w',encoding='utf-8').write('\n'.join(md)+'\n'); print('\n'.join(md))

def _bay_hinh(a):
    bo,ban,dai,gio,seed=a; ov,bn=B.NGAN[ban]
    m=B.tao_uav(bo,11.0,dt=B.DT,them={**ov,**({'battery.soc0':.5} if dai else {})},gioi_han_nguon=not bn); T=600. if dai else 90.
    with B._thay_the(B.DocLQI,B.EMSDai if dai else B.EMSP1):
        L,_=kich_ban.chay(m,lenh=B.lenh_dai if dai else B.lenh(0,3.),Tend=T,Va0=B.V,h0=B.H0,gio=Gio(gio,Tend=T+1,dt=B.DT,seed=seed,V=B.V),wn_th=9.)
    return {k:np.asarray(L[k][::5]) for k in('t','h','h_c','dt_app','P_mot','soc')}

def hinh():
    from scripts.kieu_hinh import ap_dung,dau_phay,nhan_tren,luu,khung,COT2,XAM,DO_GH,MAU,NET
    plt=ap_dung()
    with Pool(os.cpu_count()) as p:
        a,ab,n,nb=p.map(_bay_hinh,[('A','đủ giới hạn',0,'mil_vua',8),('A','bỏ trần ga',0,'mil_vua',8),('B','đủ giới hạn',1,'khong',0),('B','bỏ giới hạn nguồn',1,'khong',0)])
    f,ax=plt.subplots(3,2,figsize=(COT2,5.2),sharex='col',constrained_layout=True)
    for j,(d,b,ten) in enumerate(((a,ab,'Bỏ trần ga'),(n,nb,'Bỏ giới hạn nguồn'))):
        x=ax[0,j]; x.plot(d['t'],d['h_c'],color=XAM,lw=2,label='Yêu cầu'); x.plot(b['t'],b['h'],color=MAU[0],ls=NET[1],label=ten); x.plot(d['t'],d['h'],color=MAU[1],label='Đủ giới hạn'); x.set_ylabel('Độ cao (m)'); khung(x.legend(loc='lower right' if j==0 else 'upper right'))
    ax[1,0].plot(a['t'],a['dt_app']*100,color=MAU[1]); ax[1,0].axhline(100,color=DO_GH,ls='--'); ax[1,0].set_ylabel('Ga (%)'); ax[1,0].set_ylim(40,108)
    g=Gio('mil_vua',Tend=91.,dt=B.DT,seed=8,V=B.V); tt=np.arange(0,90,B.DT); w=np.array([g(t)[1][2] for t in tt]); ws=np.convolve(w,np.ones(500)/500,'same')
    ax[2,0].plot(tt,w,color='#bdbdbd',lw=.4,label='Tức thời'); ax[2,0].plot(tt,ws,color=MAU[0],label='Trung bình 5 s'); ax[2,0].set_ylabel('Không khí đi xuống (m/s)'); khung(ax[2,0].legend(loc='upper right'))
    ax[1,1].plot(nb['t'],nb['P_mot'],color=MAU[0],ls=NET[1],label='Cần'); ax[1,1].plot(n['t'],n['P_mot'],color=MAU[1],label='Nhận được'); ax[1,1].axhline(455,color=DO_GH,ls='--',label='Riêng pin nhiên liệu: 455 W'); ax[1,1].set_ylabel('Công suất động cơ (W)'); ax[1,1].set_ylim(-200,1900); khung(ax[1,1].legend(loc='upper right'))
    ax[2,1].plot(n['t'],n['soc']*100,color=MAU[0]); ax[2,1].axhline(30,color=DO_GH,ls='--'); ax[2,1].set_ylabel('Ắc quy (%)'); ax[2,1].set_ylim(28,36)
    for i,row in enumerate((('(a) Trần ga: độ cao','(d) Nguồn: độ cao, lần leo thứ ba'),('(b) Ga','(e) Công suất động cơ'),('(c) Gió đứng','(f) Ắc quy'))):
        for j in(0,1): nhan_tren(ax[i,j],row[j]); dau_phay(ax[i,j].xaxis,ax[i,j].yaxis)
    ax[2,0].set_xlim(0,90); ax[2,1].set_xlim(380,600)
    for x in ax[2]: x.set_xlabel('Thời gian (s)')
    luu(f,'docs/bao_cao/hinh_2026-12-26_hai_chuyen.png')

if __name__=='__main__':
    {'bay':bay,'phan_tich':phan_tich,'hinh':hinh,'cong_thuc':cong_thuc}[sys.argv[1]]()
