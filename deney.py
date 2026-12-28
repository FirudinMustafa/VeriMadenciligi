"""Super ikili • ortak protokol ve iki ayrı öznitelik seçimi."""
from pathlib import Path
import json, time, platform, sys, os
Path('.cache').mkdir(exist_ok=True)
os.environ['MPLCONFIGDIR']=str(Path('.cache').resolve())
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import sklearn
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.feature_selection import SelectKBest, f_classif, SelectFromModel
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier, ExtraTreesClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix, ConfusionMatrixDisplay, make_scorer
from sklearn.inspection import permutation_importance
from threadpoolctl import threadpool_limits
S=445
out=Path('sonuclar')
out.mkdir(exist_ok=True)
target='satisfaction'
dosya={'Ağaç':'Agac'}  # dosya adlarında Türkçe karakter kullanmıyoruz
uyeler={'Ortak':'Ortak referans','Ugur':'Uğur Kaynar','Firudin':'Firudin Mustafayev'}
cats=['Gender','Customer Type','Type of Travel','Class']
nums=['Age','Flight Distance','Departure Delay in Minutes','Arrival Delay in Minutes']
services=['Inflight wifi service','Departure/Arrival time convenient','Ease of Online booking','Gate location','Food and drink','Online boarding','Seat comfort','Inflight entertainment','On-board service','Leg room service','Baggage handling','Checkin service','Inflight service','Cleanliness']
fields=nums+cats+services
ids=['Unnamed: 0','id']
metrics={'F1':'f1_macro','ACC':'accuracy','P':make_scorer(precision_score,zero_division=0),'R':make_scorer(recall_score,zero_division=0)}
def oku(ad):
    df=pd.read_csv('data/'+ad+'.csv')
    assert set(df)==set(fields+ids+[target]) and len(df)=={'train':103904,'test':25976}[ad], 'Veri sürümünü kontrol edin'
    y=df[target].map({'satisfied':1,'neutral or dissatisfied':0})
    assert y.notna().all()
    return df,df[fields],y
def kaydet(fig,name):
    fig.tight_layout()
    fig.savefig(out/(name+'.png'),dpi=150,bbox_inches='tight')
    plt.close(fig)
def kesif():
    df,x,y=oku('train')
    labels=['Yaş','Uçuş mesafesi','Kalkış gecikmesi','Varış gecikmesi','Cinsiyet','Müşteri bağlılığı','Yolculuk amacı','Kabin sınıfı','Wi-Fi','Saat uygunluğu','Çevrim içi rezervasyon','Kapı konumu','Yiyecek ve içecek','Çevrim içi biniş','Koltuk rahatlığı','Eğlence','Uçak içi hizmet','Diz mesafesi','Bagaj','Kontuar işlemleri','Uçuş hizmeti','Temizlik','Satır dizini','Kayıt numarası','Genel memnuniyet']
    rows=[]
    for c,l in zip(fields+ids+[target],labels):
        v=df[c]
        typ='nominal' if c in cats+[target] else 'sıralı' if c in services else 'sayısal'
        unit=' / '.join(sorted(v.dropna().unique())) if typ=='nominal' else {'Age':'yıl','Flight Distance':'birim belirtilmemiş',nums[2]:'dk',nums[3]:'dk'}.get(c,('1–5, 0 uygulanamaz' if c==services[0] else '0 ayrı, 1–5 puan') if c in services else 'indeks')
        rows.append([c,l,typ,unit,round(v.isna().mean()*100,4),'dışarıda' if c in ids else 'hedef' if c==target else 'girdi'])
    pd.DataFrame(rows,columns=['Sütun','Anlam','Tür','Birim veya değer','Eksik % (eğitim)','Rol']).to_csv(out/'sozluk.csv',index=False,encoding='utf-8-sig')
    corr=x[nums+services].corr(method='spearman')
    corr.to_csv(out/'korelasyon.csv')
    x[nums+services].describe().T.to_csv(out/'dagilim.csv')
    rates=y.groupby(x['Online boarding']).agg(['mean','size'])
    rates.to_csv(out/'binis.csv')
    fig,a=plt.subplots(1,2,figsize=(9,3.2))
    a[0].bar(['Nötr veya olumsuz','Memnun'],y.value_counts().sort_index(),color=['#285475','#00857a'])
    a[0].set(title='Eğitim örneklemi',ylabel='Kayıt sayısı',xlabel='Anket yanıtı')
    a[1].bar(rates.index,rates['mean']*100,color='#00857a')
    a[1].set(title='Çevrim içi biniş',ylabel='Memnun yolcu (%)',xlabel='Biniş puanı (0 ayrı kategori)',ylim=(0,100))
    kaydet(fig,'anket')
    fig,a=plt.subplots(1,2,figsize=(9,3.2))
    a[0].hist(x.Age,bins=16,color='#285475')
    a[0].set(title='Yaş dağılımı',xlabel='Yaş (yıl)',ylabel='Kayıt sayısı')
    a[1].hist(np.log1p(x[nums[2]]),bins=20,color='#00857a')
    a[1].set(title='Kalkış gecikmesi',xlabel='ln(1 + gecikme / dk)',ylabel='Kayıt sayısı',yscale='log')
    kaydet(fig,'yas')
    # Öznitelikler arasındaki ve öznitelik ile hedef arasındaki ilişkiler
    kisa=dict(zip(fields,labels))
    fig,a=plt.subplots(figsize=(8,6.4))
    im=a.imshow(corr,cmap='RdBu_r',vmin=-1,vmax=1)
    a.set_xticks(range(len(corr)),[kisa[c] for c in corr],rotation=60,ha='right',fontsize=8)
    a.set_yticks(range(len(corr)),[kisa[c] for c in corr],fontsize=8)
    a.set(title='Sayısal ve sıralı öznitelikler arasındaki korelasyon',xlabel='Öznitelik',ylabel='Öznitelik')
    fig.colorbar(im,label='Spearman katsayısı (birimsiz)')
    kaydet(fig,'korelasyon')
    hedef=x[nums+services].corrwith(y,method='spearman').sort_values()
    hedef.to_csv(out/'hedef.csv')
    fig,a=plt.subplots(1,2,figsize=(10,4.4))
    a[0].barh([kisa[c] for c in hedef.index],hedef,color='#285475')
    a[0].tick_params(axis='y',labelsize=8)
    a[0].set(title='Memnuniyetle tek değişkenli ilişki',xlabel='Spearman katsayısı (birimsiz)',ylabel='Öznitelik')
    oran=pd.concat({kisa[c]:y.groupby(x[c]).mean()*100 for c in cats})
    oran.to_csv(out/'kategori.csv')
    a[1].barh([f'{k}: {v}' for k,v in oran.index],oran,color='#00857a')
    a[1].tick_params(axis='y',labelsize=8)
    a[1].set(title='Kategorilere göre memnuniyet',xlabel='Memnun yolcu (%)',ylabel='Kategori',xlim=(0,100))
    kaydet(fig,'hedef')
    d=x[nums[2]]
    q1,q3=d.quantile([.25,.75])
    uc=corr.where(np.triu(np.ones(corr.shape),1).astype(bool)).stack().sort_values(ascending=False)
    info=dict(uc=float((d>q3+1.5*(q3-q1)).mean()),sinir=float(q3+1.5*(q3-q1)),cift=[[*k,float(v)] for k,v in uc.head(3).items()],pos=int(y.sum()),missing=int(x[nums[3]].isna().sum()),repeat=int(df.duplicated().sum()),similar=int(df.drop(columns=ids).duplicated().sum()),rho=float(corr.loc[nums[2],nums[3]]),maxdelay=float(x[nums[2]].max()),low=float(rates.loc[1,'mean']),high=float(rates.loc[5,'mean']),zero=int((x[services]==0).any(axis=1).sum()),age=[int(x.Age.min()),int(x.Age.max())])
    (out/'eda.json').write_text(json.dumps(info))
    return info
def hazirla():
    # Sıfır ile en düşük geçerli puanı aynı kabul etmemek için ayrı kategoriler.
    return ColumnTransformer([('say',make_pipeline(SimpleImputer(strategy='median'),StandardScaler()),nums),('anket',make_pipeline(SimpleImputer(strategy='most_frequent'),OneHotEncoder(handle_unknown='ignore',sparse_output=False,dtype=np.float32)),cats+services)],verbose_feature_names_out=False)
def sec(yol):
    if yol=='Ugur':
        return SelectKBest(f_classif,k=40)
    if yol=='Firudin':
        return SelectFromModel(ExtraTreesClassifier(n_estimators=32,max_depth=12,random_state=S,n_jobs=2),threshold=-np.inf,max_features=50)
    return 'passthrough'
def adaylar():
    return {'Kukla':(DummyClassifier(strategy='most_frequent'),{}),
    'Lojistik':(LogisticRegression(max_iter=800,random_state=S),{'model__C':[0.1,1.0]}),
    'Ağaç':(DecisionTreeClassifier(min_samples_leaf=8,random_state=S),{'model__max_depth':[8,16]}),
    'RF':(RandomForestClassifier(n_estimators=64,min_samples_leaf=2,n_jobs=2,random_state=S),{'model__max_depth':[14,None]}),
    'ET':(ExtraTreesClassifier(n_estimators=64,min_samples_leaf=2,n_jobs=2,random_state=S),{'model__max_depth':[14,None]})}
def puan(y,p):
    return [f1_score(y,p,average='macro'),accuracy_score(y,p),precision_score(y,p,zero_division=0),recall_score(y,p)]

def karsilastir(yol,yaz=True):
    _,x,y=oku('train')
    folds=list(StratifiedKFold(5,shuffle=True,random_state=S).split(x,y))
    if yaz:np.savez(out/'katlar.npz',**{str(i):b for i,(_,b) in enumerate(folds)})
    rows=[]
    for name,(model,grid) in adaylar().items():
        print(yol,name,flush=True)
        pipe=Pipeline([('hazirlik',hazirla()),('secim',sec(yol)),('model',model)])
        search=GridSearchCV(pipe,grid,n_jobs=3,pre_dispatch=3,cv=folds,scoring=metrics,refit='F1',return_train_score=True,error_score='raise')
        with threadpool_limits(limits=1):
            search.fit(x,y)
        results=search.cv_results_
        i=search.best_index_
        features=search.best_estimator_[:-1].get_feature_names_out().tolist()
        row=dict(yol=yol,model=name,n=len(features),ayar=search.best_params_,egitim=results['mean_train_F1'][i],sn=search.refit_time_)
        for m in metrics:
            row[m]=results['mean_test_'+m][i]
            row[m+'ss']=results['std_test_'+m][i]
        if yaz:
            pd.DataFrame(results).to_csv(out/f'{yol}_{dosya.get(name,name)}_arama.csv',index=False)
            (out/f'{yol}_secim.txt').write_text('\n'.join(features),encoding='utf8')
        rows.append(row)
    if yaz:pd.DataFrame(rows).to_json(out/f'{yol}.json',orient='records',force_ascii=False,double_precision=15)
    return pd.DataFrame(rows)
def son_test():
    t=pd.concat([pd.read_json(out/(k+'.json')) for k in ('Ortak','Ugur','Firudin')],ignore_index=True)
    t['kazanan']=t.index==t.F1.idxmax()
    _,x,y=oku('train')
    fitted={}
    for k,g in t.groupby('yol'):
        i=g.F1.idxmax()
        r=t.loc[i]
        model=adaylar()[r.model][0]
        pipe=Pipeline([('hazirlik',hazirla()),('secim',sec(k)),('model',model)]).set_params(**r.ayar)
        with threadpool_limits(limits=1):
            fitted[i]=pipe.fit(x,y)
    # Modeller kilitlendikten sonra tek test oturumu
    df,z,b=oku('test')
    assert not set(df.id).intersection(pd.read_csv('data/train.csv',usecols=['id']).id)
    for i,pipe in fitted.items():
        p=pipe.predict(z)
        t.loc[i,['T'+m for m in metrics]]=puan(b,p)
        if t.loc[i,'kazanan']:
            cm=confusion_matrix(b,p)
            np.savetxt(out/'matris.csv',cm,fmt='%d',delimiter=',')
            fig,a=plt.subplots(figsize=(5,3.4))
            ConfusionMatrixDisplay(cm,display_labels=['Diğer','Memnun']).plot(ax=a,cmap='Blues',colorbar=False,values_format='d')
            a.set(title='Nihai test • kayıt sayısı',xlabel='Tahmin',ylabel='Gerçek yanıt')
            kaydet(fig,'matris')
            sub=[]
            for col in ['Gender','Class', 'Age']:
                groups=z[col] if col!='Age' else pd.cut(z.Age,[0,24,44,64,150])
                for label,idx in groups.groupby(groups,observed=True).groups.items():
                    sub.append([str(label),len(idx),b.loc[idx].mean(),*puan(b.loc[idx],p[idx])])
            pd.DataFrame(sub,columns=['Grup','N','Memnun',*metrics]).to_csv(out/'gruplar.csv',index=False)
            importance=permutation_importance(pipe,z,b,scoring='f1_macro',n_repeats=3,max_samples=1.0,random_state=S)
            s=pd.Series(importance.importances_mean,index=fields).sort_values(ascending=False)
            s.to_csv(out/'onem.csv')
            fig,a=plt.subplots(figsize=(7,3))
            s.head(6).sort_values().plot.barh(ax=a,color='#00857a')
            a.set(title='En etkili altı değişken',xlabel='Makro F1 kaybı (puan)',ylabel='Değişken')
            kaydet(fig,'onem')
            errors=z.assign(gercek=b,tahmin=p,hata=p!=b)
            errors.groupby(['Class','Type of Travel']).hata.agg(['size','mean']).to_csv(out/'hatalar.csv')
    t.to_csv(out/'ekip.csv',index=False,encoding='utf-8-sig')
    return t
def dogrula(yol,t):
    """Defterde yeniden eğitilen sonuçların ekip tablosuyla aynı olduğunu denetler."""
    e=pd.read_csv(out/'ekip.csv')
    e=e[e.yol==yol].reset_index(drop=True)
    fark=max(np.abs(e[m]-t[m]).max() for m in metrics)
    assert list(e.model)==list(t.model) and fark<5e-3,f'Ekip tablosundan sapma var: {fark:.6f}'
    print(f'Ekip tablosuyla en büyük fark: {fark:.6f}')
def ozet(yol,t):
    """Ortak referans + üyenin bu defterde eğittiği modeller. Test skorları tek test oturumundan gelir."""
    e=pd.read_csv(out/'ekip.csv')
    t=t.merge(e[['yol','model',*['T'+m for m in metrics]]],on=['yol','model'])
    t=pd.concat([e[e.yol=='Ortak'],t],ignore_index=True)
    for m in metrics:
        t[m]=[('* ' if a==t[m].max() else '')+f'{a:.4f} ± {b:.4f}' for a,b in zip(t[m],t[m+'ss'])]
    t['yol']=t.yol.map(uyeler)
    t=t[['yol','model','n',*metrics,'egitim','sn',*['T'+m for m in metrics]]].round(4).fillna('—')
    return t.rename(columns={'yol':'Üye / yol','model':'Model','n':'Öznitelik sayısı','F1':'Makro F1 (ÇD)','ACC':'Doğruluk (ÇD)','P':'Kesinlik (ÇD)','R':'Duyarlılık (ÇD)','egitim':'Eğitim makro F1','sn':'Eğitim süresi (sn)','TF1':'Test makro F1','TACC':'Test doğruluk','TP':'Test kesinlik','TR':'Test duyarlılık'})
if __name__=='__main__':
    start=time.time()
    print(kesif())
    for yol in ['Ortak','Ugur','Firudin']:
        karsilastir(yol)
    son_test()
    (out/'ortam.txt').write_text(f'Python {sys.version.split()[0]}, sklearn {sklearn.__version__}, pandas {pd.__version__}, NumPy {np.__version__}, {platform.platform()}, {platform.processor()}, süre {(time.time()-start)/60:.1f} dk.',encoding='utf8')
    import rapor
    rapor.yaz()
