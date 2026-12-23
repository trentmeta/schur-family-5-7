/* audit_cnf.c -- independent clause-shape audit for symbolic CNFs.
 * Written separately from encoder.c: decodes each variable id back to
 * its meaning using only the frozen numbering in REDUCTION.md /
 * encoder.c header, checks every clause is one of the seven allowed
 * shapes with the coefficient identities holding, checks family
 * counts against combinatorially recomputed expectations, and checks
 * for duplicate clauses (64-bit hash + sort). Prepared with AI
 * assistance.
 *
 * Usage: audit_cnf s t B J file.cnf [--control] [--no-dup]
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

static int S,T,B,J,M,NE,CMAX,control;
static int *ea,*eb,*eidx;
static long long fam[7];
static const char *famname[7] = {"exactly","R1","Rtrans","Rforbid","P0","Ptrans","Pforbid"};

static int idxof(int a,int b){
    if(a<0||a>M||b<-B||b>B) return -1;
    return eidx[a*(2*B+1)+(b+B)];
}
/* decode var id: kind 0=col(i,idx) 1=R(i,j,idx) 2=P(c,j,idx); -1 bad */
static int decode(int v,int *p,int *q,int *idx){
    int colvars=3*NE, rvars=((S-1)+(T-1))*NE;
    if(v<1) return -1;
    v--;
    if(v<colvars){ *idx=v/3; *p=v%3+1; *q=0; return 0; }
    v-=colvars;
    if(v<rvars){
        int layer=v/NE; *idx=v%NE;
        if(layer<S-1){ *p=1; *q=layer+1; } else { *p=2; *q=layer-(S-1)+1; }
        return 1;
    }
    v-=rvars;
    if(v<CMAX*(J+1)*NE){
        int blk=v/NE; *idx=v%NE;
        *p=blk/(J+1)+1; *q=blk%(J+1);
        return 2;
    }
    return -1;
}
static int cmp_u64(const void *a,const void *b){
    uint64_t x=*(const uint64_t*)a,y=*(const uint64_t*)b;
    return x<y?-1:x>y?1:0;
}

int main(int argc,char**argv){
    if(argc<6){fprintf(stderr,"audit_cnf s t B J file [--control] [--no-dup]\n");return 2;}
    S=atoi(argv[1]);T=atoi(argv[2]);B=atoi(argv[3]);J=atoi(argv[4]);
    const char*path=argv[5]; int nodup=0; control=0;
    for(int i=6;i<argc;i++){
        if(!strcmp(argv[i],"--control"))control=1;
        else if(!strcmp(argv[i],"--no-dup"))nodup=1;
        else {fprintf(stderr,"bad flag %s\n",argv[i]);return 2;}
    }
    M=S*T-T-1; CMAX=B<M?B:M;
    eidx=malloc(sizeof(int)*(M+1)*(2*B+1));
    ea=malloc(sizeof(int)*(M+1)*(2*B+1));
    eb=malloc(sizeof(int)*(M+1)*(2*B+1));
    NE=0;
    for(int a=0;a<=M;a++)for(int b=-B;b<=B;b++){
        int keep=1;
        if(a==0&&b<=0)keep=0;
        if(a==M&&b>=(control?-1:0))keep=0;
        eidx[a*(2*B+1)+(b+B)]=keep?NE:-1;
        if(keep){ea[NE]=a;eb[NE]=b;NE++;}
    }
    long long vars=3LL*NE+((S-1)+(T-1))*(long long)NE+(long long)CMAX*(J+1)*NE;
    /* expected family counts, recomputed combinatorially */
    long long pair2=0;
    for(int e=0;e<NE;e++)for(int f=0;f<NE;f++)
        if(idxof(ea[e]+ea[f],eb[e]+eb[f])>=0)pair2++;
    /* pruned expectations: reachability recomputed here */
    unsigned char *reach=calloc((size_t)(CMAX+1)*(J+1)*NE,1);
    #define R(c,j,e) reach[((size_t)(c)*(J+1)+(j))*NE+(e)]
    for(int c=1;c<=CMAX;c++){ R(c,0,idxof(c,-c))=1;
      for(int j=1;j<=J;j++)for(int x=0;x<NE;x++)if(R(c,j-1,x))
        for(int y=0;y<NE;y++){int z=idxof(ea[x]+ea[y],eb[x]+eb[y]-c); if(z>=0)R(c,j,z)=1;} }
    long long ptrans=0,pforbid=0;
    for(int c=1;c<=CMAX;c++)for(int j=1;j<=J;j++)for(int x=0;x<NE;x++)if(R(c,j-1,x))
      for(int y=0;y<NE;y++) if(idxof(ea[x]+ea[y],eb[x]+eb[y]-c)>=0)ptrans++;
    for(int c=1;c<=CMAX;c++)for(int j=0;j<=J;j++)for(int x=0;x<NE;x++)if(R(c,j,x))pforbid++;
    long long expect[7];
    expect[0]=4LL*NE; expect[1]=2LL*NE;
    expect[2]=((S-2)+(T-2))*pair2; expect[3]=2LL*NE;
    expect[4]=CMAX; expect[5]=ptrans; expect[6]=pforbid;
    long long expclauses=0; for(int i=0;i<7;i++)expclauses+=expect[i];

    FILE*f=fopen(path,"rb");
    if(!f){perror("fopen");return 1;}
    /* read header line */
    char line[256];
    long long hvars=-1,hclauses=-1;
    while(fgets(line,sizeof line,f)){
        if(line[0]=='c')continue;
        if(line[0]=='p'){sscanf(line,"p cnf %lld %lld",&hvars,&hclauses);break;}
        fprintf(stderr,"bad header line: %s",line);return 1;
    }
    if(hvars!=vars||hclauses!=expclauses){
        fprintf(stderr,"HEADER MISMATCH header vars=%lld clauses=%lld expected vars=%lld clauses=%lld\n",
                hvars,hclauses,vars,expclauses);
        return 1;
    }
    uint64_t *hashes=NULL; size_t nh=0,hcap=0;
    if(!nodup){hcap=1<<20;hashes=malloc(hcap*sizeof(uint64_t));}
    /* streaming int parser over the rest of the file */
    size_t bufcap=1<<20; char*buf=malloc(bufcap);
    int lits[8]; int nl=0; long long clause_no=0;
    int cur=0,sign=1,indigit=0;
    size_t rd;
    int bad=0;
    while(!bad&&(rd=fread(buf,1,bufcap,f))>0){
        for(size_t pos=0;pos<rd&&!bad;pos++){
            char ch=buf[pos];
            if(ch>='0'&&ch<='9'){cur=cur*10+(ch-'0');indigit=1;continue;}
            if(ch=='-'){sign=-1;continue;}
            if(ch==' '||ch=='\n'||ch=='\r'||ch=='\t'){
                if(!indigit)continue;
                int lit=sign*cur; cur=0;sign=1;indigit=0;
                if(lit==0){
                    clause_no++;
                    /* classify lits[0..nl-1] */
                    int kind[3],p[3],q[3],ix[3],sgn[3];
                    if(nl<2||nl>3){fprintf(stderr,"clause %lld bad length %d\n",clause_no,nl);bad=1;break;}
                    for(int i=0;i<nl;i++){
                        sgn[i]=lits[i]>0?1:-1;
                        kind[i]=decode(lits[i]>0?lits[i]:-lits[i],&p[i],&q[i],&ix[i]);
                        if(kind[i]<0){fprintf(stderr,"clause %lld var out of range %d\n",clause_no,lits[i]);bad=1;break;}
                    }
                    if(bad)break;
                    int famid=-1;
                    int ks[3]={0,S,T};
                    if(nl==3&&kind[0]==0&&kind[1]==0&&kind[2]==0
                       &&sgn[0]>0&&sgn[1]>0&&sgn[2]>0
                       &&ix[0]==ix[1]&&ix[1]==ix[2]
                       &&p[0]==1&&p[1]==2&&p[2]==3) famid=0;
                    else if(nl==2&&kind[0]==0&&kind[1]==0&&sgn[0]<0&&sgn[1]<0
                       &&ix[0]==ix[1]&&p[0]<p[1]) famid=0;
                    else if(nl==2&&kind[0]==0&&kind[1]==1&&sgn[0]<0&&sgn[1]>0
                       &&p[0]==p[1]&&(p[0]==1||p[0]==2)&&q[1]==1&&ix[0]==ix[1]) famid=1;
                    else if(nl==3&&kind[0]==1&&kind[1]==0&&kind[2]==1
                       &&sgn[0]<0&&sgn[1]<0&&sgn[2]>0
                       &&p[0]==p[1]&&p[1]==p[2]&&(p[0]==1||p[0]==2)
                       &&q[2]==q[0]+1&&q[0]>=1&&q[2]<=ks[p[0]]-1
                       &&ea[ix[2]]==ea[ix[0]]+ea[ix[1]]
                       &&eb[ix[2]]==eb[ix[0]]+eb[ix[1]]) famid=2;
                    else if(nl==2&&kind[0]==1&&kind[1]==0&&sgn[0]<0&&sgn[1]<0
                       &&p[0]==p[1]&&(p[0]==1||p[0]==2)
                       &&q[0]==ks[p[0]]-1&&ix[0]==ix[1]) famid=3;
                    else if(nl==2&&kind[0]==0&&kind[1]==2&&sgn[0]<0&&sgn[1]>0
                       &&p[0]==3&&ea[ix[0]]==0&&eb[ix[0]]==p[1]
                       &&q[1]==0&&ea[ix[1]]==p[1]&&eb[ix[1]]==-p[1]) famid=4;
                    else if(nl==3&&kind[0]==2&&kind[1]==0&&kind[2]==2
                       &&sgn[0]<0&&sgn[1]<0&&sgn[2]>0
                       &&p[0]==p[2]&&p[1]==3&&q[2]==q[0]+1&&q[2]<=J
                       &&ea[ix[2]]==ea[ix[0]]+ea[ix[1]]
                       &&eb[ix[2]]==eb[ix[0]]+eb[ix[1]]-p[0]) famid=5;
                    else if(nl==2&&kind[0]==2&&kind[1]==0&&sgn[0]<0&&sgn[1]<0
                       &&p[1]==3&&ix[0]==ix[1]) famid=6;
                    if(famid<0){
                        fprintf(stderr,"clause %lld UNRECOGNISED shape:",clause_no);
                        for(int i=0;i<nl;i++)fprintf(stderr," %d",lits[i]);
                        fprintf(stderr,"\n");bad=1;break;
                    }
                    fam[famid]++;
                    if(!nodup){
                        uint64_t h=1469598103934665603ULL;
                        for(int i=0;i<nl;i++){h^=(uint64_t)(uint32_t)lits[i];h*=1099511628211ULL;}
                        h^=(uint64_t)nl;
                        if(nh==hcap){hcap*=2;hashes=realloc(hashes,hcap*sizeof(uint64_t));}
                        hashes[nh++]=h;
                    }
                    nl=0;
                }else{
                    if(nl>=8){fprintf(stderr,"clause too long\n");bad=1;break;}
                    lits[nl++]=lit;
                }
            }
        }
    }
    fclose(f);
    if(bad)return 1;
    if(clause_no!=expclauses){
        fprintf(stderr,"CLAUSE COUNT MISMATCH read=%lld expected=%lld\n",clause_no,expclauses);
        return 1;
    }
    for(int i=0;i<7;i++){
        printf("family %-8s read=%lld expected=%lld %s\n",famname[i],fam[i],expect[i],
               fam[i]==expect[i]?"OK":"MISMATCH");
        if(fam[i]!=expect[i])return 1;
    }
    if(!nodup){
        qsort(hashes,nh,sizeof(uint64_t),cmp_u64);
        long long dup=0;
        for(size_t i=1;i<nh;i++)if(hashes[i]==hashes[i-1])dup++;
        printf("duplicate clause hashes: %lld (of %zu clauses)\n",dup,nh);
        if(dup)return 1;
    }
    printf("AUDIT OK vars=%lld clauses=%lld |E|=%d M=%d\n",vars,expclauses,NE,M);
    return 0;
}
