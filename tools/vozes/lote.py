"""Chatterbox pt-BR gravando várias falas ao mesmo tempo no processador (mesmos pesos e mesma amostragem do pacote original).
O original faz uma fala por vez. Aqui o T3, que escolhe os sons, roda em lote e em bfloat16; o S3Gen, que gera a onda, roda depois."""
import math,time,torch,torch.nn.functional as F
from chatterbox.mtl_tts import punc_norm,T3Cond
from chatterbox.models.s3tokenizer import SPEECH_VOCAB_SIZE
CABECAS={12:15,13:11,9:2}   # cabeças de atenção que seguem o texto (as mesmas do AlignmentStreamAnalyzer)
SOBRA=45                    # quadros (25 por segundo) que a voz ainda pode soar depois de chegar ao fim do texto
CAUDA=11                    # quadros nos últimos sinais do texto antes de encerrar; o original usa 5 (0,2 s) e corta a última sílaba das vozes lentas

class Falante:
    """Voz de referência já analisada."""
    def __init__(s,m,wav):
        with torch.no_grad(): m.prepare_conditionals(wav,exaggeration=.5)   # sem isto cada voz guarda centenas de MB de gradientes
        s.t3=m.conds.t3; s.gen=m.conds.gen

class Motor:
    def __init__(s,m,tipo=torch.bfloat16):
        s.m=m; s.t=m.t3; s.f=m.t3.tfmr; s.d=tipo; s.f.to(tipo); s.cab=torch.nn.Linear(1024,s.t.speech_head.weight.shape[0],bias=False); s.cab.weight=torch.nn.Parameter(s.t.speech_head.weight.detach().to(tipo),requires_grad=False)
        s.eos=s.t.hp.stop_speech_token; s.bos=s.t.hp.start_speech_token
    def entrada(s,fal,texto,emo):
        """(condicionada, sem texto): os vetores de entrada de uma fala, iguais aos do pacote original."""
        c=T3Cond(speaker_emb=fal.t3.speaker_emb,cond_prompt_speech_tokens=fal.t3.cond_prompt_speech_tokens,emotion_adv=emo*torch.ones(1,1,1)); ce=s.t.prepare_conditioning(c)[0]
        k=s.m.tokenizer.text_to_tokens(punc_norm(texto),language_id="pt"); k=F.pad(F.pad(k,(1,0),value=s.t.hp.start_text_token),(0,1),value=s.t.hp.stop_text_token)
        p=s.t.text_pos_emb(k); p=p[0] if p.dim()==3 else p; e=s.t.text_emb(k)[0]; b=s.t.speech_emb(torch.tensor([[s.bos]]))[0]+s.t.speech_pos_emb.get_fixed_embedding(0).view(1,-1)
        return torch.cat([ce,e+p,b,b]),torch.cat([ce,p.expand_as(e),b,b]),ce.shape[0],k.shape[1]
    def passo(s,x,pos,mask,t0,N):
        B,T,_=x.shape; cos,sin=s.f.rotary_emb(x,pos); cos=cos[:,None].to(s.d); sin=sin[:,None].to(s.d); at=0.
        gira=lambda z:torch.cat((-z[...,32:],z[...,:32]),-1)
        for i,l in enumerate(s.f.layers):
            h=l.input_layernorm(x); a=l.self_attn; q,k,v=(p(h).view(B,T,16,64).transpose(1,2) for p in (a.q_proj,a.k_proj,a.v_proj)); q=q*cos+gira(q)*sin; k=k*cos+gira(k)*sin
            s.K[i][:,:,t0:t0+T]=k; s.V[i][:,:,t0:t0+T]=v; K=s.K[i][:,:,:t0+T]; o=F.scaled_dot_product_attention(q,K,s.V[i][:,:,:t0+T],attn_mask=mask)
            if i in CABECAS: c=CABECAS[i]; w=(q[:N,c].float()@K[:N,c].float().transpose(-1,-2))/8; at=at+torch.softmax(w.masked_fill(~mask[:N,0],-1e9),-1)
            x=x+a.o_proj(o.transpose(1,2).reshape(B,T,1024)); x=x+l.mlp(l.post_attention_layernorm(x))
        return s.cab(s.f.norm(x[:,-1:]))[:,0].float(),at/3
    @torch.inference_mode()
    def sons(s,itens,cfg=.5,temp=.8,pena=2.,min_p=.05,maximo=750):
        """itens: [(falante,texto,emoção,semente)] -> [(sons, terminou, por quê)]"""
        N=len(itens); E=[s.entrada(i[0],i[1],i[2]) for i in itens]; L=max(e[0].shape[0] for e in E); B=2*N; maximo=min(maximo,4*max(e[3] for e in E)+75); g=[torch.Generator().manual_seed(i[3]) for i in itens]
        cw=torch.tensor([i[4] if len(i)>4 else cfg for i in itens])[:,None]
        X=torch.zeros(B,L,1024); M=torch.zeros(B,L+maximo,dtype=torch.bool)
        for i,(c,u,_,_) in enumerate(E): X[i,L-len(c):]=c; X[N+i,L-len(u):]=u; M[i,L-len(c):]=True; M[N+i,L-len(u):]=True
        pos=(M.long().cumsum(-1)-1).clamp(min=0); s.K=[torch.zeros(B,16,L+maximo,64,dtype=s.d) for _ in s.f.layers]; s.V=[torch.zeros_like(k) for k in s.K]
        tri=torch.ones(L,L,dtype=torch.bool).tril(); mk=(tri[None]&M[:,None,:L]); mk=mk|torch.eye(L,dtype=torch.bool)[None]
        lg,at=s.passo(X.to(s.d),pos[:,:L],mk[:,None],0,N); vivos=list(range(N)); S=[e[3] for e in E]; ini=[L-S[i]-2 for i in range(N)]
        saida=[[] for _ in range(N)]; vis=torch.zeros(N,lg.shape[-1],dtype=torch.bool); vis[:,s.bos]=True; tp=[0]*N; fim=[None]*N; A=[at[i,L-2:L,ini[i]:ini[i]+S[i]].clone() for i in range(N)]; res=[None]*N
        for i in range(N): A[i][:,1:]=0
        s.trilha=[dict(S=S[i],c=[]) for i in range(N)]
        for q in range(maximo):
            n=len(vivos); l=lg[:n]+cw[vivos]*(lg[:n]-lg[n:]); forca=[None]*n
            for r,i in enumerate(vivos):
                a=A[i][-1]; c=int(a.argmax()); Si=S[i]; s.trilha[i]["c"].append(c)
                if -4<c-tp[i]<7: tp[i]=c
                # O original se perde quando a posição dá um salto e nunca mais percebe que o texto acabou; aqui bastam 8 dos últimos 10 quadros no fim.
                if fim[i] is None and (tp[i]>=Si-3 or (len(tr:=s.trilha[i]["c"])>Si and sum(x>=Si-3 for x in tr[-10:])>=8)): fim[i]=A[i].shape[0]
                o=saida[i]; dup=len(o)>=2 and o[-1]==o[-2]; trava=len(o)>=4 and len(set(o[-4:]))==1
                if fim[i] is not None:
                    R=A[i][fim[i]:]
                    if len(R) and R[:,-3:].sum(0).max()>=CAUDA: forca[r]="cauda"
                    elif len(R) and R[:,:-5].max(1).values.sum()>5: forca[r]="repetiu"
                    elif dup: forca[r]="fim"
                    elif A[i].shape[0]-fim[i]>SOBRA: forca[r]="sobra"
                elif trava: forca[r]="travou"
                if c<Si-3 and Si>5: l[r,s.eos]=-2**15
            v=vis[vivos]; l=torch.where(v,torch.where(l<0,l*pena,l/pena),l)/temp; p=torch.softmax(l,-1); l=l.masked_fill(p<min_p*p.max(-1,keepdim=True).values,-math.inf); p=torch.softmax(l,-1); novo=[]; sai=[]
            for r,i in enumerate(vivos):
                k=s.eos if forca[r] else int(torch.multinomial(p[r],1,generator=g[i]))
                if k==s.eos: res[i]=(saida[i],fim[i] is not None,forca[r] or "normal"); sai.append(r)
                saida[i].append(k); vis[i,k]=True; novo.append(k)
            if len(sai)==n: break
            if sai:
                fica=[r for r in range(n) if r not in sai]; ix=torch.tensor(fica+[r+n for r in fica]); T0=L+q
                for z in (s.K,s.V):
                    for j in range(len(z)): b=torch.empty(len(ix),16,z[j].shape[2],64,dtype=s.d); b[:,:,:T0]=z[j][:,:,:T0].index_select(0,ix); z[j]=b
                M=M[ix]; pos=pos[ix]; vivos=[vivos[r] for r in fica]; novo=[novo[r] for r in fica]; n=len(vivos)
            e=s.t.speech_emb(torch.tensor(novo)[:,None])+s.t.speech_pos_emb.get_fixed_embedding(q+1).view(1,1,-1); T0=L+q; M[:,T0]=True; ps=(M[:,:T0+1].long().sum(-1)-1)[:,None]
            lg,at=s.passo(torch.cat([e,e]).to(s.d),ps,M[:,None,None,:T0+1],T0,n)
            for r,i in enumerate(vivos): a=at[r,0:1,ini[i]:ini[i]+S[i]].clone(); a[:,q+2:]=0; A[i]=torch.cat([A[i],a])
        for i in range(N): res[i]=res[i] or (saida[i],False,"limite")
        s.K=s.V=None; return res
    @torch.inference_mode()
    def onda(s,sons,fal):
        k=torch.tensor([x for x in sons if x<SPEECH_VOCAB_SIZE]); w,_=s.m.s3gen.inference(speech_tokens=k,ref_dict=dict(fal.gen)); return s.m.watermarker.apply_watermark(w.squeeze(0).numpy(),sample_rate=s.m.sr)
